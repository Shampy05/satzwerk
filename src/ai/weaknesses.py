"""Deterministic Weakness ranking and Pattern status from First submissions.

Replaces the un-decayed Error Ledger ranking with a recency-weighted,
burst-dampened, stage-aware model over `first_submission_stats` plus 30-day
L5 reveal counts from `draft_cards` (learning plan L11, Invariant #8).
"""

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.constants import CEFR_RANK, TAXONOMY, CEFRLevel, Language, PatternCode
from src.ai.models import (
    Draft,
    DraftCard,
    FirstSubmissionStats,
    Submission,
    WritingTask,
)
from src.ai.schema import LedgerSummaryResponse, PatternInsight, PatternStatusKind

LOOKBACK_DAYS = 56
RECENT_WINDOW_DAYS = 14
HALF_LIFE_DAYS = 14.0
WORD_FLOOR = 100.0
DEGRADED_WEIGHT = 0.5
CEFR_AT_OR_BELOW_MULTIPLIER = 2.0
PREREQUISITE_STAGE_MULTIPLIER = 1.25
L5_STEP_BOOST = 0.25
L5_MAX_REVEALS = 2
COOLDOWN_MULTIPLIERS = (0.35, 0.65)
STABILIZING_MIN_RECENT_CLEAN_DRAFTS = 2
TOP_WEAKNESSES_LIMIT = 3
STABILIZING_LIMIT = 3


@dataclass(frozen=True)
class SubmissionSnapshot:
    """One First submission row projected for pure Weakness scoring."""

    submitted_at: datetime
    word_count: int
    error_counts: Mapping[str, int]
    degraded: bool | None = False


@dataclass(frozen=True)
class PatternScore:
    """Ranked priority and breakdown for one active treatable Pattern."""

    code: PatternCode
    score: float
    rate_per_100_words: float
    recent_errors: int
    drafts_affected: int
    l5_reveals: int


@dataclass(frozen=True)
class TaskSelectionInputs:
    """Deterministic inputs for choosing a Writing Task's Target patterns."""

    weaknesses: list[PatternCode]
    stabilizing: list[PatternCode]
    recent_targets: list[list[PatternCode]]


def _now() -> datetime:
    return datetime.now(UTC)


def _age_days(submitted_at: datetime, now: datetime) -> float:
    return max(0.0, (now - submitted_at).total_seconds() / 86400.0)


def _time_weight(submitted_at: datetime, now: datetime, degraded: bool | None) -> float:
    weight = 0.5 ** (_age_days(submitted_at, now) / HALF_LIFE_DAYS)
    if degraded:
        weight *= DEGRADED_WEIGHT
    return weight


def _effective_errors(raw_count: int) -> float:
    if raw_count <= 0:
        return 0.0
    return 1.0 + 0.5 * (raw_count - 1)


def _windowed_chronological(
    submissions: Sequence[SubmissionSnapshot], now: datetime
) -> list[SubmissionSnapshot]:
    cutoff = now - timedelta(days=LOOKBACK_DAYS)
    in_window = [s for s in submissions if s.submitted_at >= cutoff]
    return sorted(in_window, key=lambda s: s.submitted_at)


def _treatable_codes_in_snapshot(
    snapshot: SubmissionSnapshot, language: Language
) -> list[tuple[PatternCode, int]]:
    items: list[tuple[PatternCode, int]] = []
    for raw_code, count in snapshot.error_counts.items():
        if count <= 0:
            continue
        try:
            code = PatternCode(raw_code)
        except ValueError:
            continue
        meta = TAXONOMY[code]
        if meta["language"] != language or not meta["treatable"]:
            continue
        items.append((code, count))
    return items


def _cooldown_multiplier(
    code: PatternCode, recent_targets: Sequence[Sequence[PatternCode]] | None
) -> float:
    if not recent_targets:
        return 1.0
    for idx, targets in enumerate(recent_targets[: len(COOLDOWN_MULTIPLIERS)]):
        if code in targets:
            return COOLDOWN_MULTIPLIERS[idx]
    return 1.0


def _trailing_clean_and_last_error(
    windowed: Sequence[SubmissionSnapshot], language: Language
) -> dict[PatternCode, tuple[int, datetime]]:
    last_index: dict[PatternCode, int] = {}
    for idx, sub in enumerate(windowed):
        for code, _ in _treatable_codes_in_snapshot(sub, language):
            last_index[code] = idx
    total = len(windowed)
    return {
        code: ((total - 1) - idx, windowed[idx].submitted_at)
        for code, idx in last_index.items()
    }


def stabilizing_patterns(
    submissions: Sequence[SubmissionSnapshot],
    *,
    language: Language,
    now: datetime,
) -> list[PatternCode]:
    """Patterns with errors in the lookback window that are now clean across recent Drafts.

    Ordered oldest last-error first so the stalest pattern is checked first.
    """
    windowed = _windowed_chronological(submissions, now)
    tracking = _trailing_clean_and_last_error(windowed, language)
    candidates = [
        (last_at, code)
        for code, (trailing_clean, last_at) in tracking.items()
        if trailing_clean >= STABILIZING_MIN_RECENT_CLEAN_DRAFTS
    ]
    candidates.sort(key=lambda item: (item[0], item[1].value))
    return [code for _, code in candidates]


def score_patterns(
    submissions: Sequence[SubmissionSnapshot],
    *,
    user_cefr: CEFRLevel,
    language: Language,
    now: datetime,
    l5_reveals: Mapping[PatternCode, int] | None = None,
    recent_targets: Sequence[Sequence[PatternCode]] | None = None,
    include_stabilizing: bool = False,
) -> list[PatternScore]:
    """Rank treatable Patterns from recent First submissions and L5 reveals."""
    windowed = _windowed_chronological(submissions, now)
    if not windowed:
        return []

    tracking = _trailing_clean_and_last_error(windowed, language)
    excluded = (
        set()
        if include_stabilizing
        else {
            code
            for code, (trailing_clean, _) in tracking.items()
            if trailing_clean >= STABILIZING_MIN_RECENT_CLEAN_DRAFTS
        }
    )

    weighted_words = 0.0
    weighted_errors: dict[PatternCode, float] = defaultdict(float)
    drafts_affected: dict[PatternCode, int] = defaultdict(int)
    recent_errors: dict[PatternCode, int] = defaultdict(int)

    for sub in windowed:
        weight = _time_weight(sub.submitted_at, now, sub.degraded)
        weighted_words += weight * max(0, sub.word_count)
        is_recent = _age_days(sub.submitted_at, now) <= RECENT_WINDOW_DAYS
        for code, count in _treatable_codes_in_snapshot(sub, language):
            if code in excluded:
                continue
            weighted_errors[code] += weight * _effective_errors(count)
            drafts_affected[code] += 1
            if is_recent:
                recent_errors[code] += count

    if not weighted_errors:
        return []

    denominator = max(WORD_FLOOR, weighted_words)
    user_rank = CEFR_RANK[user_cefr]
    reveals = l5_reveals or {}

    active_stages = {
        stage
        for code in weighted_errors
        if (stage := TAXONOMY[code]["stage"]) is not None
    }
    lowest_broken_stage = min(active_stages) if len(active_stages) > 1 else None

    scored: list[PatternScore] = []
    for code, eff_sum in weighted_errors.items():
        meta = TAXONOMY[code]
        rate = (eff_sum / denominator) * 100.0
        multiplier = (
            CEFR_AT_OR_BELOW_MULTIPLIER if CEFR_RANK[meta["cefr"]] <= user_rank else 1.0
        )
        if lowest_broken_stage is not None and meta["stage"] == lowest_broken_stage:
            multiplier *= PREREQUISITE_STAGE_MULTIPLIER
        code_reveals = max(0, reveals.get(code, 0))
        if code_reveals:
            multiplier *= 1.0 + L5_STEP_BOOST * min(code_reveals, L5_MAX_REVEALS)
        multiplier *= _cooldown_multiplier(code, recent_targets)

        scored.append(
            PatternScore(
                code=code,
                score=rate * multiplier,
                rate_per_100_words=rate,
                recent_errors=recent_errors[code],
                drafts_affected=drafts_affected[code],
                l5_reveals=code_reveals,
            )
        )

    scored.sort(
        key=lambda item: (
            -item.score,
            -item.drafts_affected,
            -item.recent_errors,
            item.code.value,
        )
    )
    return scored


def _is_improving(
    code: PatternCode,
    windowed: Sequence[SubmissionSnapshot],
    now: datetime,
    trailing_clean: int,
) -> bool:
    if trailing_clean >= 1:
        return True
    recent_err, recent_words = 0, 0
    prior_err, prior_words = 0, 0
    for sub in windowed:
        count = max(0, sub.error_counts.get(code.value, 0))
        words = max(0, sub.word_count)
        if _age_days(sub.submitted_at, now) <= RECENT_WINDOW_DAYS:
            recent_err += count
            recent_words += words
        else:
            prior_err += count
            prior_words += words
    if prior_err <= 0 or recent_err <= 0:
        return False
    recent_rate = recent_err / max(WORD_FLOOR, float(recent_words))
    prior_rate = prior_err / max(WORD_FLOOR, float(prior_words))
    return recent_rate < prior_rate


def build_ledger_summary(
    submissions: Sequence[SubmissionSnapshot],
    *,
    user_cefr: CEFRLevel,
    language: Language,
    now: datetime,
    l5_reveals: Mapping[PatternCode, int] | None = None,
) -> LedgerSummaryResponse:
    """Build the learner-facing Focus and Stabilizing pattern summary."""
    windowed = _windowed_chronological(submissions, now)
    tracking = _trailing_clean_and_last_error(windowed, language)
    reveals = l5_reveals or {}

    ranked = score_patterns(
        windowed,
        user_cefr=user_cefr,
        language=language,
        now=now,
        l5_reveals=reveals,
    )
    focus: list[PatternInsight] = []
    for item in ranked[:TOP_WEAKNESSES_LIMIT]:
        trailing_clean = tracking[item.code][0]
        status = (
            PatternStatusKind.IMPROVING
            if _is_improving(item.code, windowed, now, trailing_clean)
            else PatternStatusKind.FOCUS
        )
        focus.append(
            PatternInsight(
                pattern_code=item.code,
                status=status,
                recent_errors=item.recent_errors,
                needed_rewrite=item.l5_reveals > 0,
                drafts_affected=item.drafts_affected,
            )
        )

    all_scores = {
        item.code: item
        for item in score_patterns(
            windowed,
            user_cefr=user_cefr,
            language=language,
            now=now,
            l5_reveals=reveals,
            include_stabilizing=True,
        )
    }
    stabilizing_codes = stabilizing_patterns(windowed, language=language, now=now)
    stabilizing = [
        PatternInsight(
            pattern_code=code,
            status=PatternStatusKind.STABILIZING,
            recent_errors=all_scores[code].recent_errors,
            needed_rewrite=all_scores[code].l5_reveals > 0,
            drafts_affected=all_scores[code].drafts_affected,
        )
        for code in stabilizing_codes[:STABILIZING_LIMIT]
        if code in all_scores
    ]

    return LedgerSummaryResponse(
        language=language,
        first_submissions_window=len(windowed),
        focus=focus,
        stabilizing=stabilizing,
    )


class WeaknessService:
    @staticmethod
    async def _load_snapshots(
        db: AsyncSession, user_id: int, language: Language, since: datetime
    ) -> list[SubmissionSnapshot]:
        rows = (
            await db.scalars(
                select(FirstSubmissionStats)
                .where(
                    FirstSubmissionStats.user_id == user_id,
                    FirstSubmissionStats.language == language,
                    FirstSubmissionStats.submitted_at >= since,
                )
                .order_by(FirstSubmissionStats.submitted_at)
            )
        ).all()
        return [
            SubmissionSnapshot(
                submitted_at=row.submitted_at,
                word_count=row.word_count,
                error_counts=row.error_counts,
                degraded=row.degraded,
            )
            for row in rows
        ]

    @staticmethod
    async def _load_l5_reveals(
        db: AsyncSession, user_id: int, language: Language, since: datetime
    ) -> dict[PatternCode, int]:
        rows = (
            await db.execute(
                select(DraftCard.pattern_code, func.count(func.distinct(Draft.id)))
                .join(Submission, DraftCard.submission_id == Submission.id)
                .join(Draft, Submission.draft_id == Draft.id)
                .where(
                    Draft.user_id == user_id,
                    Draft.language == language,
                    DraftCard.correction_revealed_at.is_not(None),
                    DraftCard.correction_revealed_at >= since,
                )
                .group_by(DraftCard.pattern_code)
            )
        ).all()
        reveals: dict[PatternCode, int] = {}
        for raw_code, count in rows:
            try:
                code = PatternCode(raw_code)
            except ValueError:
                continue
            reveals[code] = int(count)
        return reveals

    @staticmethod
    async def recent_targets(
        db: AsyncSession,
        user_id: int,
        language: Language,
        limit: int = len(COOLDOWN_MULTIPLIERS),
    ) -> list[list[PatternCode]]:
        rows = (
            await db.scalars(
                select(WritingTask.target_patterns)
                .where(
                    WritingTask.user_id == user_id,
                    WritingTask.language == language,
                )
                .order_by(desc(WritingTask.created_at), desc(WritingTask.id))
                .limit(limit)
            )
        ).all()
        targets: list[list[PatternCode]] = []
        for raw_list in rows:
            parsed: list[PatternCode] = []
            for raw_code in raw_list:
                try:
                    parsed.append(PatternCode(raw_code))
                except ValueError:
                    continue
            targets.append(parsed)
        return targets

    @staticmethod
    async def rank(
        db: AsyncSession,
        user_id: int,
        user_cefr: CEFRLevel,
        language: Language,
        *,
        apply_cooldown: bool = False,
        now: datetime | None = None,
    ) -> list[PatternScore]:
        current = now or _now()
        since = current - timedelta(days=LOOKBACK_DAYS)
        snapshots = await WeaknessService._load_snapshots(db, user_id, language, since)
        reveals = await WeaknessService._load_l5_reveals(db, user_id, language, since)
        targets = (
            await WeaknessService.recent_targets(db, user_id, language)
            if apply_cooldown
            else None
        )
        return score_patterns(
            snapshots,
            user_cefr=user_cefr,
            language=language,
            now=current,
            l5_reveals=reveals,
            recent_targets=targets,
        )

    @staticmethod
    async def summary(
        db: AsyncSession,
        user_id: int,
        user_cefr: CEFRLevel,
        language: Language,
        *,
        now: datetime | None = None,
    ) -> LedgerSummaryResponse:
        current = now or _now()
        since = current - timedelta(days=LOOKBACK_DAYS)
        snapshots = await WeaknessService._load_snapshots(db, user_id, language, since)
        reveals = await WeaknessService._load_l5_reveals(db, user_id, language, since)
        return build_ledger_summary(
            snapshots,
            user_cefr=user_cefr,
            language=language,
            now=current,
            l5_reveals=reveals,
        )

    @staticmethod
    async def task_selection_inputs(
        db: AsyncSession,
        user_id: int,
        user_cefr: CEFRLevel,
        language: Language,
        *,
        now: datetime | None = None,
    ) -> TaskSelectionInputs:
        current = now or _now()
        since = current - timedelta(days=LOOKBACK_DAYS)
        snapshots = await WeaknessService._load_snapshots(db, user_id, language, since)
        reveals = await WeaknessService._load_l5_reveals(db, user_id, language, since)
        targets = await WeaknessService.recent_targets(db, user_id, language)
        ranked = score_patterns(
            snapshots,
            user_cefr=user_cefr,
            language=language,
            now=current,
            l5_reveals=reveals,
            recent_targets=targets,
        )
        return TaskSelectionInputs(
            weaknesses=[item.code for item in ranked],
            stabilizing=stabilizing_patterns(snapshots, language=language, now=current),
            recent_targets=targets,
        )
