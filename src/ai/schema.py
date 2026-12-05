from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field

from src.ai.constants import CEFRLevel, Language, PatternCode, TaskLength, TextType


class Card(BaseModel):
    quote: str = Field(description="L2: The exact broken words from the draft")
    pattern_code: PatternCode = Field(
        description="L3: Exactly one error category code from the allowed taxonomy"
    )
    explanation: str = Field(
        description="L4: The grammar mechanism, in English. MUST NOT contain any word the correction adds to the quote"
    )
    correction: str = Field(description="L5: The corrected words")


class Analysis(BaseModel):
    cards: list[Card] = Field(description="List of error cards detected in the draft")
    confirmed_hypotheses: list[str] = Field(
        description="List of words marked with ? in the draft that are grammatically correct"
    )


class CreateDraftRequest(BaseModel):
    """The First submission of a new Draft."""

    text: str = Field(min_length=1)
    target_level: CEFRLevel | None = None
    language: Language | None = None
    writing_task_id: int | None = Field(
        default=None,
        description="The Writing Task this Draft answers; omit for a free Draft",
    )


class ReviseDraftRequest(BaseModel):
    """A Revision; language and level come from the Draft's First submission."""

    text: str = Field(min_length=1)


class CardFeedback(BaseModel):
    """L1–L4 of a Card. L5 is only served by the correction endpoint."""

    id: int
    sentence_index: int = Field(description="L1")
    quote: str = Field(description="L2")
    pattern_code: PatternCode = Field(description="L3")
    explanation: str = Field(description="L4")
    new_in_revision: bool = Field(
        default=False,
        description="No Card of the previous Submission points at this Error",
    )


class SubmissionResult(BaseModel):
    draft_id: int
    submission_number: int
    completed: bool
    cards: list[CardFeedback]
    confirmed_hypotheses: list[str]


class RevealedCorrection(BaseModel):
    card_id: int
    correction: str = Field(description="L5")


class CriticRule(StrEnum):
    """The judged Checks the critic owns."""

    CODE = "code"
    FALSE_POSITIVE = "false_positive"
    MISSED_ERROR = "missed_error"
    GAP = "gap"
    EXPLANATION = "explanation"
    CORRECTION = "correction"


class SemanticCritique(BaseModel):
    card: int | None = Field(
        description="The number of the card this is about, or null for a missed error"
    )
    quote: str = Field(
        description="The exact words of the draft this is about, copied character for "
        "character: the card's quote, or for a missed error the words that contain it"
    )
    message: str = Field(
        description="What is wrong and why; for a missed error, also the pattern code"
    )
    rule: CriticRule = Field(description="The rule this critique is about")
    pattern_code: PatternCode | None = Field(
        description="For a `code` critique, the right code from the taxonomy, which "
        "must differ from the card's code; null for every other rule"
    )


class SemanticEvaluation(BaseModel):
    critiques: list[SemanticCritique] = Field(
        description="One entry per rule violation; an empty list [] when every card passes"
    )


class CreateWritingTaskRequest(BaseModel):
    target_level: CEFRLevel | None = None
    language: Language | None = None
    length: TaskLength = Field(
        default=TaskLength.SHORT,
        description="Task length: short (about 30 words), medium (about 60) or long (about 120)",
    )
    text_type: TextType | Literal["any"] = Field(
        default="any",
        description="Text type, or 'any' to get the one the learner has had least recently",
    )


class Requirement(BaseModel):
    """What the learner must express so that they produce one Target pattern."""

    pattern_code: PatternCode = Field(
        description="The Target pattern this requirement makes the learner produce"
    )
    text: str = Field(
        description="In English: what to express. May name one target-language "
        "trigger word, never where it goes, an inflected form, a phrase or a sentence"
    )


class WordBankEntry(BaseModel):
    lemma: str = Field(
        description="Dictionary form: a noun with its article, a verb as its infinitive"
    )
    english: str = Field(description="The English meaning")


class WritingTaskResponse(BaseModel):
    """A stored Writing Task. Send its `id` with the First submission."""

    id: int
    language: Language
    cefr_level: CEFRLevel
    task_length: TaskLength
    text_type: TextType
    exam_task: str | None = Field(
        description="The Goethe or DELF writing task this one is like, when its "
        "Text type, CEFR level and Task length all match one"
    )
    scenario: str
    target_patterns: list[PatternCode]
    requirements: list[Requirement]
    word_bank: list[WordBankEntry]


class WritingTask(BaseModel):
    """The generator's structured output (not the stored row).

    The Target patterns are chosen in Python and passed in; the model only
    writes the text around them (learning plan L24).
    """

    scenario: str = Field(
        description="1-2 English sentences: an everyday situation with one light "
        "twist, who the learner writes to and in what form. No grammar instructions"
    )
    requirements: list[Requirement] = Field(
        description="Exactly one requirement per Target pattern"
    )
    word_bank: list[WordBankEntry] = Field(
        description="4-6 target-language words the scenario needs, in dictionary form"
    )


class StreakResponse(BaseModel):
    """The learner's Streak and progress towards this week's Practice days."""

    streak_weeks: int = Field(
        description="Consecutive ISO weeks with enough Practice days, ending "
        "last week, plus this week once it has enough"
    )
    practice_days_this_week: int
    days_needed: int = Field(description="Practice days that make a week count")


class PatternStatusKind(StrEnum):
    FOCUS = "focus"
    IMPROVING = "improving"
    STABILIZING = "stabilizing"


class PatternInsight(BaseModel):
    """Deterministic summary of one treatable Pattern from recent First submissions."""

    pattern_code: PatternCode
    status: PatternStatusKind
    recent_errors: int
    needed_rewrite: bool
    drafts_affected: int


class LedgerSummaryResponse(BaseModel):
    """Actionable view of a learner's recent Pattern focus and stabilizing check-ins."""

    language: Language
    first_submissions_window: int
    focus: list[PatternInsight]
    stabilizing: list[PatternInsight]
