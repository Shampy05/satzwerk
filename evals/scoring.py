"""Score the Analyzer's Cards against a golden-set Case. Pure: no LLM, no I/O.

A Card matches a label the way the server matches the same Error across
Submissions (`same_error`): the same pattern, and one quote containing the
other.
"""

import math
from dataclasses import dataclass
from enum import StrEnum
from typing import Literal

from evals.golden import Case, Tier
from src.ai.schema import Analysis, Card
from src.ai.utils import same_error

RunStatus = Literal["ok", "degraded", "failed"]


class Outcome(StrEnum):
    CORRECT = "correct"
    WRONG_CODE = "wrong_code"
    FALSE = "false"
    FORBIDDEN = "forbidden"
    IGNORED = "ignored"
    UNLABELLED = "unlabelled"


JUDGED = frozenset(
    {Outcome.CORRECT, Outcome.WRONG_CODE, Outcome.FALSE, Outcome.FORBIDDEN}
)


def _overlaps(a: str, b: str) -> bool:
    a, b = a.strip(), b.strip()
    return a in b or b in a


def classify(card: Card, case: Case) -> tuple[Outcome, str | None]:
    """Judge one Card, with a note saying why when it is not plainly correct.

    A forbidden span wins over everything. A Card on a labelled Error with
    another code is `wrong_code` when the label is certain and `ignored`
    otherwise, like a Card on an unsure or out-of-scope label.
    """
    for rule in case.forbidden:
        if _overlaps(card.quote, rule.quote) and (
            rule.pattern_codes is None or card.pattern_code in rule.pattern_codes
        ):
            return Outcome.FORBIDDEN, rule.reason

    card_key = (str(card.pattern_code), card.quote)
    for label in case.expected:
        if same_error(card_key, (str(label.pattern_code), label.quote)):
            if label.tier is Tier.CERTAIN:
                return Outcome.CORRECT, None
            return Outcome.IGNORED, f"{label.tier} label"

    for label in case.expected:
        if _overlaps(card.quote, label.quote):
            if label.tier is Tier.CERTAIN:
                return Outcome.WRONG_CODE, f"labelled {label.pattern_code}"
            return Outcome.IGNORED, f"{label.tier} label"

    return (Outcome.FALSE if case.exhaustive else Outcome.UNLABELLED), None


@dataclass(frozen=True)
class ScoredCard:
    quote: str
    pattern_code: str
    correction: str
    outcome: Outcome
    note: str | None


@dataclass(frozen=True)
class RunResult:
    """One Analyzer run on one Case."""

    case_id: str
    status: RunStatus
    iterations: int
    seconds: float
    cards: list[ScoredCard]
    missed: list[str]
    labels_total: int

    @property
    def labels_found(self) -> int:
        return self.labels_total - len(self.missed)

    def count(self, *outcomes: Outcome) -> int:
        return sum(card.outcome in outcomes for card in self.cards)


def score_run(
    case: Case,
    analysis: Analysis | None,
    *,
    status: RunStatus,
    iterations: int,
    seconds: float,
) -> RunResult:
    """Score one run. A failed run (no analysis) finds no labels."""
    cards = analysis.cards if analysis else []
    scored = [
        ScoredCard(c.quote, str(c.pattern_code), c.correction, *classify(c, case))
        for c in cards
    ]
    certain = [label for label in case.expected if label.tier is Tier.CERTAIN]
    missed = [
        label.quote
        for label in certain
        if not any(
            same_error(
                (str(c.pattern_code), c.quote), (str(label.pattern_code), label.quote)
            )
            for c in cards
        )
    ]
    return RunResult(
        case_id=case.id,
        status=status,
        iterations=iterations,
        seconds=seconds,
        cards=scored,
        missed=missed,
        labels_total=len(certain),
    )


def percentile(values: list[float], p: float) -> float | None:
    """Nearest-rank percentile; None for no values."""
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return ordered[rank - 1]


def ratio(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


@dataclass(frozen=True)
class Summary:
    analyses: int
    failed: int
    degraded: int
    forbidden_hits: int
    correct: int
    wrong_code: int
    false: int
    unlabelled: int
    labels_found: int
    labels_total: int
    latency_p50: float | None
    latency_p95: float | None
    mean_iterations: float | None

    @property
    def judged(self) -> int:
        return self.correct + self.wrong_code + self.false + self.forbidden_hits

    @property
    def precision(self) -> float | None:
        """Correct Cards over every judged Card (unlabelled and ignored Cards left out)."""
        return ratio(self.correct, self.judged)

    @property
    def recall(self) -> float | None:
        return ratio(self.labels_found, self.labels_total)


def summarise(runs: list[RunResult]) -> Summary:
    seconds = [r.seconds for r in runs if r.status != "failed"]
    return Summary(
        analyses=len(runs),
        failed=sum(r.status == "failed" for r in runs),
        degraded=sum(r.status == "degraded" for r in runs),
        forbidden_hits=sum(r.count(Outcome.FORBIDDEN) for r in runs),
        correct=sum(r.count(Outcome.CORRECT) for r in runs),
        wrong_code=sum(r.count(Outcome.WRONG_CODE) for r in runs),
        false=sum(r.count(Outcome.FALSE) for r in runs),
        unlabelled=sum(r.count(Outcome.UNLABELLED) for r in runs),
        labels_found=sum(r.labels_found for r in runs),
        labels_total=sum(r.labels_total for r in runs),
        latency_p50=percentile(seconds, 50),
        latency_p95=percentile(seconds, 95),
        mean_iterations=(sum(r.iterations for r in runs) / len(runs) if runs else None),
    )
