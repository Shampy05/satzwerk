from pydantic import BaseModel, Field

from src.ai.constants import CEFRLevel, Language, PatternCode


class Card(BaseModel):
    quote: str = Field(description="L2: The exact broken words from the draft")
    pattern_code: PatternCode = Field(
        description="L3: Exactly one error category code from the allowed taxonomy"
    )
    explanation: str = Field(
        description="L4: Pedagogical rule hint that MUST NOT contain any words from the correction"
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


class SubmissionResult(BaseModel):
    draft_id: int
    submission_number: int
    completed: bool
    cards: list[CardFeedback]
    confirmed_hypotheses: list[str]


class RevealedCorrection(BaseModel):
    card_id: int
    correction: str = Field(description="L5")


class SemanticEvaluation(BaseModel):
    critiques: list[str] = Field(
        description="List of specific rule violations found; MUST be an empty list [] if all 3 rules pass"
    )
    is_valid: bool = Field(
        description="True if critiques is empty []; False only if critiques is non-empty"
    )


class CreateWritingTaskRequest(BaseModel):
    target_level: CEFRLevel | None = None
    language: Language | None = None


class WritingTaskResponse(BaseModel):
    """A stored Writing Task. Send its `id` with the First submission."""

    id: int
    language: Language
    cefr_level: CEFRLevel
    scenario: str
    target_patterns: list[PatternCode]


class WritingTask(BaseModel):
    """The generator's structured output (not the stored row)."""

    scenario: str = Field(
        description="A short writing task in English with specific target-language grammar constraints for the learner"
    )
    target_patterns: list[PatternCode] = Field(
        description="The grammar pattern codes targetted by this writing task"
    )


class StreakResponse(BaseModel):
    """The learner's Streak and progress towards this week's Practice days."""

    streak_weeks: int = Field(
        description="Consecutive ISO weeks with enough Practice days, ending "
        "last week, plus this week once it has enough"
    )
    practice_days_this_week: int
    days_needed: int = Field(description="Practice days that make a week count")
