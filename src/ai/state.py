from dataclasses import dataclass
from typing import NotRequired, TypedDict

from src.ai.constants import CEFRLevel, Language
from src.ai.schema import Analysis


@dataclass(frozen=True)
class Critique:
    """What one failed Check reports back to the generator.

    `card` is the 1-based number of the Card it is about, or None when it is
    about the analysis as a whole (a missed Error, an uncovered Hypothesis).
    """

    card: int | None
    check: str
    message: str


class State(TypedDict):
    draft: str
    analysis: Analysis | None
    critiques: list[Critique]
    is_valid: bool
    iterations: int
    fallback: NotRequired[Analysis | None]
    cefr_level: NotRequired[CEFRLevel]
    language: NotRequired[Language]
