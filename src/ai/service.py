import hashlib
import time
from collections import Counter
from dataclasses import dataclass
from typing import cast

import sentry_sdk
import structlog
from langchain_core.runnables import RunnableConfig
from opentelemetry import trace
from pydantic import ValidationError
from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession
from valkey.exceptions import ValkeyError

from src.ai.constants import (
    ANALYZER_VERSION,
    CEFR_RANK,
    TAXONOMY,
    CEFRLevel,
    Language,
    PatternCode,
)
from src.ai.exceptions import CardGenerationFailedException
from src.ai.graph import graph
from src.ai.metrics import (
    CacheResult,
    analysis_degraded,
    analysis_failures,
    analysis_iterations,
    cache_lookups,
)
from src.ai.schema import Analysis
from src.ai.state import State
from src.auth.models import UserErrorLedger
from src.cache import valkey_client
from src.observability import tracer

DRAFT_CACHE_TTL_SECONDS = 86400

log = structlog.get_logger(__name__)


def _langsmith_config() -> RunnableConfig:
    """Tag the LangSmith run with the OTel trace id so the two can be joined."""
    ctx = trace.get_current_span().get_span_context()
    if not ctx.is_valid:
        return RunnableConfig()
    return RunnableConfig(metadata={"otel_trace_id": format(ctx.trace_id, "032x")})


@dataclass(frozen=True)
class AnalyzerResult:
    """The Cards to serve for one Submission.

    `degraded` marks a Degraded analysis (ADR 0008): the critic still objected
    when the Analyzer ran out of attempts, so these Cards passed only the exact
    Checks.
    """

    analysis: Analysis
    degraded: bool = False


class AIService:
    @staticmethod
    def _draft_cache_key(
        text: str,
        cefr_level: CEFRLevel,
        language: Language = Language.DE,
    ) -> str:
        digest = hashlib.sha256(text.strip().encode("utf-8")).hexdigest()
        return f"ai:draft:v{ANALYZER_VERSION}:{language}:{cefr_level}:{digest}"

    @staticmethod
    async def analyze_text(
        text: str,
        cefr_level: CEFRLevel = CEFRLevel.A1,
        language: Language = Language.DE,
    ) -> AnalyzerResult:
        """Produce validated Cards for one Submission's text (cache, then graph).

        Pure analysis: nothing here touches the Error Ledger or stored Drafts.
        Raises CardGenerationFailedException only when no result passed every
        exact Check; a result the critic still objects to is served degraded.
        """
        with tracer.start_as_current_span("ai.analyze_draft") as span:
            started = time.perf_counter()
            labels = {"language": str(language), "cefr": str(cefr_level)}
            span.set_attribute("ai.language", str(language))
            span.set_attribute("ai.cefr_level", str(cefr_level))

            cache_key = AIService._draft_cache_key(text, cefr_level, language)
            analysis: Analysis | None = None
            cache_result: CacheResult = "miss"

            try:
                cached_payload = await valkey_client.get(cache_key)
                if cached_payload:
                    analysis = Analysis.model_validate_json(cached_payload)
                    cache_result = "hit"
            except (ValkeyError, ValidationError) as exc:
                analysis = None
                cache_result = "error"
                log.warning("cache.read_failed", error_type=type(exc).__name__)

            cache_lookups.add(1, {"result": cache_result})
            span.set_attribute("ai.cache_hit", analysis is not None)

            iterations = 0
            degraded = False
            if analysis is None:
                initial_state: State = {
                    "draft": text,
                    "analysis": None,
                    "is_valid": False,
                    "critiques": [],
                    "iterations": 0,
                    "fallback": None,
                    "cefr_level": cefr_level,
                    "language": language,
                }

                final_state: State = cast(
                    State,
                    await graph.ainvoke(initial_state, config=_langsmith_config()),
                )
                iterations = final_state.get("iterations", 0)
                span.set_attribute("ai.iterations", iterations)
                analysis_iterations.record(iterations, labels)
                analysis = final_state.get("analysis")

                if not final_state.get("is_valid"):
                    analysis = final_state.get("fallback")
                    degraded = analysis is not None

                if analysis is None:
                    analysis_failures.add(1, labels)
                    log.warning("analysis.failed", iterations=iterations, **labels)
                    sentry_sdk.capture_message(
                        "Card generation exhausted AI_MAX_ITERATIONS",
                        level="warning",
                        tags={**labels, "iterations": iterations},
                    )
                    raise CardGenerationFailedException(
                        message=f"Failed to generate a valid card after {final_state['iterations']} attempts."
                    )

                if degraded:
                    analysis_degraded.add(1, labels)
                    log.warning("analysis.degraded", iterations=iterations, **labels)
                else:
                    try:
                        await valkey_client.set(
                            cache_key,
                            analysis.model_dump_json(),
                            ex=DRAFT_CACHE_TTL_SECONDS,
                        )
                    except ValkeyError as exc:
                        log.warning("cache.write_failed", error_type=type(exc).__name__)
            span.set_attribute("ai.cards_count", len(analysis.cards))
            span.set_attribute("ai.degraded", degraded)
            log.info(
                "analysis.completed",
                cache_hit=cache_result == "hit",
                iterations=iterations,
                cards_count=len(analysis.cards),
                degraded=degraded,
                duration_ms=round((time.perf_counter() - started) * 1000),
                **labels,
            )
        return AnalyzerResult(analysis, degraded)

    @staticmethod
    async def record_user_error(
        db: AsyncSession, user_id: int, codes: list[PatternCode]
    ) -> None:
        """Add one Error per code to the Error Ledger. The caller commits."""
        if not codes:
            return

        counts = Counter(codes)

        stmt = pg_insert(UserErrorLedger).values(
            [
                {
                    "user_id": user_id,
                    "pattern_code": code,
                    "error_count": count,
                    "last_error_at": func.now(),
                }
                for code, count in counts.items()
            ]
        )

        stmt = stmt.on_conflict_do_update(
            constraint="uq_user_pattern",
            set_={
                "error_count": UserErrorLedger.error_count + stmt.excluded.error_count,
                "last_error_at": func.now(),
            },
        )

        await db.execute(stmt)

    @staticmethod
    async def remove_user_errors(
        db: AsyncSession, user_id: int, counts: dict[PatternCode, int]
    ) -> None:
        """Take Repaired Errors off the Error Ledger. The caller commits.

        Rows that reach zero are deleted, so they drop out of the Weaknesses.
        """
        if not counts:
            return

        for code, count in counts.items():
            await db.execute(
                update(UserErrorLedger)
                .where(
                    UserErrorLedger.user_id == user_id,
                    UserErrorLedger.pattern_code == code,
                )
                .values(error_count=UserErrorLedger.error_count - count)
            )

        await db.execute(
            delete(UserErrorLedger).where(
                UserErrorLedger.user_id == user_id,
                UserErrorLedger.error_count <= 0,
            )
        )

    @staticmethod
    async def get_top_weaknesses(
        db: AsyncSession,
        user_id: int,
        user_cefr: CEFRLevel,
        language: Language = Language.DE,
    ) -> list[PatternCode]:
        stmt = select(UserErrorLedger).where(UserErrorLedger.user_id == user_id)
        result = await db.execute(stmt)

        rows = result.scalars().all()
        scores: dict[PatternCode, int] = {}
        user_rank = CEFR_RANK[user_cefr]

        for row in rows:
            try:
                code = PatternCode(row.pattern_code)
            except ValueError:
                continue
            meta = TAXONOMY[code]
            if meta["language"] != language or not meta["treatable"]:
                continue

            pattern_rank = CEFR_RANK[meta["cefr"]]
            if pattern_rank <= user_rank:
                scores[code] = row.error_count * 2
            else:
                scores[code] = row.error_count

        return sorted(scores, key=lambda code: scores[code], reverse=True)[:3]
