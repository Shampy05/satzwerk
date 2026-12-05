"""Run the Analyzer over the golden set and score it (the offline eval).

    uv run python -m evals.run
    uv run python -m evals.run --runs 1 --case fr-reg-chez-moi
    OPENAI_LLM_MODEL=openai/gpt-6-luna CRITIC_LLM_MODEL=openai/gpt-6-luna \\
        uv run python -m evals.run

It calls the LangGraph loop directly, like `AIService.analyze_text` without
the cache, so nothing is cached or recorded and the database isn't needed.
Every analysis is 2–6 paid LLM calls. Models and reasoning effort come from
`Settings`, so override them with environment variables as above.

Results are written to `evals/results/`; commit the run you compare against.
Exits 1 when any Card hits a forbidden span.
"""

import argparse
import asyncio
import json
import logging
import os
import subprocess
import time
from collections import defaultdict
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import litellm
import structlog
from langchain_core.runnables import RunnableConfig
from langsmith import utils as ls_utils
from litellm.integrations.custom_logger import CustomLogger
from litellm.litellm_core_utils.logging_worker import GLOBAL_LOGGING_WORKER

from evals.golden import GOLDEN_PATH, Case, load_golden
from evals.scoring import Outcome, RunResult, RunStatus, Summary, score_run, summarise
from src.ai.constants import ANALYZER_VERSION
from src.ai.graph import graph
from src.ai.schema import Analysis
from src.ai.state import State
from src.config import settings

RESULTS_DIR = Path(__file__).with_name("results")


class CostTally(CustomLogger):
    """Sums LiteLLM's priced cost over every call in the eval."""

    def __init__(self) -> None:
        super().__init__()
        self.usd = 0.0
        self.calls = 0
        self.unpriced = 0

    async def async_log_success_event(self, kwargs, response_obj, start_time, end_time):
        payload = kwargs.get("standard_logging_object") or {}
        self.calls += 1
        if cost := payload.get("response_cost"):
            self.usd += float(cost)
        else:
            self.unpriced += 1


def _quiet_logs() -> None:
    structlog.configure(
        wrapper_class=structlog.make_filtering_bound_logger(logging.WARNING)
    )
    logging.getLogger("LiteLLM").setLevel(logging.WARNING)


def _trace_to_langsmith() -> None:
    """Send eval runs to their own LangSmith project, when tracing is set up locally."""
    if (
        settings.LANGCHAIN_TRACING_V2.lower() != "true"
        or not settings.LANGCHAIN_API_KEY
    ):
        return
    os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")
    os.environ.setdefault("LANGCHAIN_API_KEY", settings.LANGCHAIN_API_KEY)
    os.environ["LANGCHAIN_PROJECT"] = f"{settings.LANGCHAIN_PROJECT}-evals"
    ls_utils.get_env_var.cache_clear()  # pyright: ignore[reportFunctionMemberAccess]


async def analyse(case: Case, run: int, stamp: str) -> RunResult:
    state: State = {
        "draft": case.text,
        "analysis": None,
        "is_valid": False,
        "critiques": [],
        "iterations": 0,
        "fallback": None,
        "cefr_level": case.cefr,
        "language": case.language,
    }
    config = RunnableConfig(
        run_name=f"eval {case.id} #{run}",
        metadata={"eval": stamp, "eval_case": case.id, "eval_run": run},
    )
    started = time.perf_counter()
    final = cast(State, await graph.ainvoke(state, config=config))
    seconds = time.perf_counter() - started

    analysis: Analysis | None = final.get("analysis")
    status: RunStatus = "ok"
    if not final.get("is_valid"):
        analysis = final.get("fallback")
        status = "degraded" if analysis else "failed"
    return score_run(
        case,
        analysis,
        status=status,
        iterations=final.get("iterations", 0),
        seconds=seconds,
    )


def _git_revision() -> str:
    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], capture_output=True, text=True, check=False
        ).stdout.strip()

    sha = git("rev-parse", "--short", "HEAD") or "unknown"
    return f"{sha}-dirty" if git("status", "--porcelain") else sha


def _pct(value: float | None) -> str:
    return "—" if value is None else f"{value:.0%}"


def _secs(value: float | None) -> str:
    return "—" if value is None else f"{value:.1f}s"


def report(
    cases: list[Case], runs: list[RunResult], summary: Summary, cost: CostTally
) -> str:
    by_case: dict[str, list[RunResult]] = defaultdict(list)
    for result in runs:
        by_case[result.case_id].append(result)

    lines = [
        (
            f"Analyzer v{ANALYZER_VERSION} · generator {settings.OPENAI_LLM_MODEL} · "
            f"critic {settings.CRITIC_LLM_MODEL} · effort {settings.LLM_REASONING_EFFORT}"
        ),
        "",
        f"{'case':<28} {'clean':>6} {'prec':>5} {'recall':>6} {'unlab':>5} {'degr':>5}",
    ]
    for case in cases:
        results = by_case[case.id]
        s = summarise(results)
        clean = sum(
            r.status != "failed" and not r.count(Outcome.FORBIDDEN) for r in results
        )
        lines.append(
            f"{case.id:<28} {f'{clean}/{len(results)}':>6} {_pct(s.precision):>5} "
            f"{_pct(s.recall):>6} {s.unlabelled:>5} {s.degraded:>5}"
        )

    per_analysis = cost.usd / summary.analyses if summary.analyses else 0.0
    lines += [
        "",
        f"Forbidden hits   {summary.forbidden_hits}  (must be 0)",
        (
            f"Precision        {_pct(summary.precision)}  "
            f"({summary.correct} correct of {summary.judged} judged; "
            f"{summary.wrong_code} wrong code, {summary.false} false; "
            f"{summary.unlabelled} unlabelled not counted)"
        ),
        (
            f"Recall           {_pct(summary.recall)}  "
            f"({summary.labels_found} of {summary.labels_total} certain labels found)"
        ),
        f"Degraded/failed  {summary.degraded}/{summary.failed} of {summary.analyses} analyses",
        (
            f"Latency          p50 {_secs(summary.latency_p50)} · "
            f"p95 {_secs(summary.latency_p95)} · "
            f"{summary.mean_iterations or 0:.1f} iterations on average"
        ),
        f"Cost             ${cost.usd:.3f} in all, ${per_analysis:.4f} per analysis"
        + (
            f" ({cost.unpriced} of {cost.calls} calls unpriced)"
            if cost.unpriced
            else ""
        ),
    ]

    review = _review_list(cases, by_case)
    if review:
        lines += ["", "To review (how many runs it happened in):", *review]
    return "\n".join(lines)


def _review_list(cases: list[Case], by_case: dict[str, list[RunResult]]) -> list[str]:
    shown = (Outcome.FORBIDDEN, Outcome.WRONG_CODE, Outcome.FALSE, Outcome.UNLABELLED)
    lines: list[str] = []
    for case in cases:
        results = by_case[case.id]
        seen: dict[tuple[str, ...], int] = defaultdict(int)
        for result in results:
            keys = {
                (str(c.outcome), c.pattern_code, c.quote, c.correction, c.note or "")
                for c in result.cards
                if c.outcome in shown
            }
            keys |= {("missed", "", quote, "", "") for quote in result.missed}
            for key in keys:
                seen[key] += 1
        if not seen:
            continue
        lines.append(f"  {case.id}")
        for (outcome, code, quote, correction, note), n in sorted(seen.items()):
            change = f" → {correction!r}" if correction else ""
            why = f"  [{note}]" if note else ""
            lines.append(
                f"    {n}/{len(results)} {outcome:<10} {code:<9} {quote!r}{change}{why}"
            )
    return lines


def save(
    path: Path,
    cases: list[Case],
    runs: list[RunResult],
    summary: Summary,
    cost: CostTally,
    runs_per_case: int,
) -> None:
    payload: dict[str, Any] = {
        "analyzer_version": ANALYZER_VERSION,
        "generator_model": settings.OPENAI_LLM_MODEL,
        "critic_model": settings.CRITIC_LLM_MODEL,
        "reasoning_effort": settings.LLM_REASONING_EFFORT,
        "max_iterations": settings.AI_MAX_ITERATIONS,
        "git": _git_revision(),
        "runs_per_case": runs_per_case,
        "cases": [c.id for c in cases],
        "summary": {
            **asdict(summary),
            "judged": summary.judged,
            "precision": summary.precision,
            "recall": summary.recall,
            "cost_usd": round(cost.usd, 6),
            "llm_calls": cost.calls,
        },
        "runs": [asdict(r) for r in runs],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


async def main(args: argparse.Namespace) -> int:
    _quiet_logs()
    _trace_to_langsmith()

    cost = CostTally()
    litellm.callbacks.append(cost)

    cases = load_golden(args.golden)
    if args.case:
        wanted = set(args.case)
        cases = [c for c in cases if c.id in wanted or wanted & set(c.tags)]
    if not cases:
        print("No cases selected.")
        return 2

    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    limit = asyncio.Semaphore(args.concurrency)
    done = 0

    async def one(case: Case, run: int) -> RunResult:
        nonlocal done
        async with limit:
            result = await analyse(case, run, stamp)
        done += 1
        print(
            f"  [{done}/{len(cases) * args.runs}] {case.id} #{run}: {result.status}",
            flush=True,
        )
        return result

    print(f"Running {len(cases)} cases × {args.runs} runs …")
    runs = await asyncio.gather(
        *(one(case, run) for case in cases for run in range(1, args.runs + 1))
    )
    await GLOBAL_LOGGING_WORKER.flush()

    summary = summarise(list(runs))
    print()
    print(report(cases, list(runs), summary, cost))

    path = RESULTS_DIR / f"{stamp}-v{ANALYZER_VERSION}.json"
    save(path, cases, list(runs), summary, cost, args.runs)
    print(f"\nSaved {path}")
    return 1 if summary.forbidden_hits else 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__.splitlines()[0] if __doc__ else None
    )
    parser.add_argument("--runs", type=int, default=3, help="runs per case (default 3)")
    parser.add_argument(
        "--case",
        action="append",
        help="only this case id or tag (repeatable)",
    )
    parser.add_argument(
        "--concurrency", type=int, default=4, help="analyses in flight (default 4)"
    )
    parser.add_argument(
        "--golden", type=Path, default=GOLDEN_PATH, help=argparse.SUPPRESS
    )
    return parser.parse_args(argv)


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(parse_args())))
