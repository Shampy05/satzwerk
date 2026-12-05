"""The golden set: hand-labelled Drafts the Analyzer is evaluated against.

One Case per line of `evals/golden.jsonl`. Loading checks every label against
its Draft, so a mistyped quote fails loudly instead of silently never
matching a Card.
"""

from collections import Counter
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from src.ai.constants import TAXONOMY, CEFRLevel, Language, PatternCode

GOLDEN_PATH = Path(__file__).with_name("golden.jsonl")


class Tier(StrEnum):
    """How sure the labellers are that a label is a real Error (learning plan L17)."""

    CERTAIN = "certain"
    UNSURE = "unsure"
    OUT_OF_SCOPE = "out-of-scope"


class Label(BaseModel):
    """One real Error in the Draft. Only `certain` labels are scored."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    quote: str = Field(min_length=1)
    pattern_code: PatternCode
    tier: Tier
    ref: str | None = Field(
        default=None,
        description="The reference grammar section that settles it; required for certain",
    )


class Forbidden(BaseModel):
    """A span that must never get a Card: a false Card seen before.

    `pattern_codes` limits it to those codes; None forbids every code.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    quote: str = Field(min_length=1)
    pattern_codes: list[PatternCode] | None = None
    reason: str = Field(min_length=1)


class Case(BaseModel):
    """One Draft with its labels.

    `exhaustive` means every Error in the Draft is labelled, so a Card that
    matches no label is a false Card. Otherwise it is only listed as
    unlabelled, for the labellers to judge.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(min_length=1)
    language: Language
    cefr: CEFRLevel
    text: str = Field(min_length=1)
    source: str = Field(min_length=1)
    tags: list[str] = Field(default_factory=list)
    exhaustive: bool
    expected: list[Label] = Field(default_factory=list)
    forbidden: list[Forbidden] = Field(default_factory=list)

    @model_validator(mode="after")
    def _labels_fit_the_draft(self) -> "Case":
        problems: list[str] = []
        for label in self.expected:
            if label.quote not in self.text:
                problems.append(f"expected quote {label.quote!r} is not in the text")
            if TAXONOMY[label.pattern_code]["language"] != self.language:
                problems.append(f"{label.pattern_code} is not a {self.language} code")
            if label.tier is Tier.CERTAIN and not label.ref:
                problems.append(f"certain label {label.quote!r} needs a ref")
        for rule in self.forbidden:
            if rule.quote not in self.text:
                problems.append(f"forbidden quote {rule.quote!r} is not in the text")
            for code in rule.pattern_codes or []:
                if TAXONOMY[code]["language"] != self.language:
                    problems.append(f"{code} is not a {self.language} code")
        if not self.exhaustive and not self.expected and not self.forbidden:
            problems.append(
                "nothing to score: add labels, forbidden spans or exhaustive"
            )
        if problems:
            raise ValueError("; ".join(problems))
        return self


class GoldenSetError(Exception):
    """The golden set file has problems; the message lists every one."""


def parse_golden(lines: list[str]) -> list[Case]:
    """Parse JSONL lines into Cases, reporting every bad line and duplicate id."""
    cases: list[Case] = []
    problems: list[str] = []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            cases.append(Case.model_validate_json(line))
        except ValidationError as exc:
            details = "; ".join(
                f"{'.'.join(map(str, e['loc'])) or 'case'}: "
                + (
                    f"{e['input']!r} is not a pattern code"
                    if e["type"] == "enum"
                    else e["msg"]
                )
                for e in exc.errors()
            )
            problems.append(f"line {number}: {details}")
    duplicates = [i for i, n in Counter(c.id for c in cases).items() if n > 1]
    problems.extend(f"duplicate id {i!r}" for i in duplicates)
    if problems:
        raise GoldenSetError("\n".join(problems))
    return cases


def load_golden(path: Path = GOLDEN_PATH) -> list[Case]:
    return parse_golden(path.read_text(encoding="utf-8").splitlines())
