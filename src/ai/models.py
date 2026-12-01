from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.ai.constants import CEFRLevel, Language, PatternCode, TaskLength
from src.database import Base


class WritingTask(Base):
    """A generated Writing Task. Any number of Drafts may answer it.

    Stored so a Draft's link to its task survives for the later
    Target-pattern attempt check. Purged with the Drafts (ADR 0001 retention).
    """

    __tablename__ = "writing_tasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    language: Mapped[Language] = mapped_column(String(5))
    cefr_level: Mapped[CEFRLevel] = mapped_column(String(5))
    scenario: Mapped[str] = mapped_column(Text)
    target_patterns: Mapped[list[PatternCode]] = mapped_column(ARRAY(String(20)))
    # Null on tasks generated before Task lengths, Requirements and Word banks
    # (learning plan L21-L23).
    task_length: Mapped[TaskLength | None] = mapped_column(String(10))
    requirements: Mapped[list[dict[str, str]] | None] = mapped_column(JSONB)
    word_bank: Mapped[list[dict[str, str]] | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )


class Draft(Base):
    """One piece of writing by a learner, across all its Submissions."""

    __tablename__ = "drafts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    # Fixed by the First submission; every Revision inherits them.
    language: Mapped[Language] = mapped_column(String(5))
    cefr_level: Mapped[CEFRLevel] = mapped_column(String(5))
    # The Writing Task this Draft answers; None for a free Draft. Checked at
    # the First submission to share the Draft's user, language and level.
    writing_task_id: Mapped[int | None] = mapped_column(
        ForeignKey("writing_tasks.id", ondelete="SET NULL"), index=True, default=None
    )
    # Repairs already credited to the Error Ledger, per pattern code. Each
    # Revision applies only the difference from this (ADR 0001).
    repair_credits: Mapped[dict[str, int]] = mapped_column(
        JSONB, default=dict, server_default=text("'{}'::jsonb")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    last_submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), index=True
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=None
    )


class Submission(Base):
    """One check of a Draft's text. Number 1 is the First submission."""

    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    draft_id: Mapped[int] = mapped_column(
        ForeignKey("drafts.id", ondelete="CASCADE"), index=True
    )
    number: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint("draft_id", "number", name="uq_submission_number"),
    )


class DraftCard(Base):
    """A stored Card. The draft text itself is never stored."""

    __tablename__ = "draft_cards"

    id: Mapped[int] = mapped_column(primary_key=True)
    submission_id: Mapped[int] = mapped_column(
        ForeignKey("submissions.id", ondelete="CASCADE"), index=True
    )
    position: Mapped[int] = mapped_column(Integer)
    sentence_index: Mapped[int] = mapped_column(Integer)
    quote: Mapped[str] = mapped_column(Text)
    pattern_code: Mapped[PatternCode] = mapped_column(String(20))
    explanation: Mapped[str] = mapped_column(Text)
    correction: Mapped[str] = mapped_column(Text)
    correction_revealed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), default=None
    )


class FirstSubmissionStats(Base):
    """Carryover data from one First submission (ADR 0002). Holds no text.

    Only ids, codes, counts and the Analyzer version. There is no foreign key
    to `drafts`, so a row outlives the Draft purge, and it is kept until the
    account is deleted. Weeks are derived from `submitted_at` when reading.
    """

    __tablename__ = "first_submission_stats"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    language: Mapped[Language] = mapped_column(String(5))
    cefr_level: Mapped[CEFRLevel] = mapped_column(String(5))
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    word_count: Mapped[int] = mapped_column(Integer)
    # Errors per pattern code, every Card counted (untreatable codes and wrong
    # hypotheses included); `{}` for a clean Draft, which is still a row.
    error_counts: Mapped[dict[str, int]] = mapped_column(JSONB)
    analyzer_version: Mapped[int] = mapped_column(Integer)
    answers_writing_task: Mapped[bool] = mapped_column(Boolean)

    __table_args__ = (
        # One learner, one language, the last N weeks (learning plan L7, L11).
        Index(
            "ix_first_submission_stats_user_language_time",
            "user_id",
            "language",
            "submitted_at",
        ),
    )


class PracticeDay(Base):
    """A day on which a learner submitted a Revision or Completed a Draft.

    One row per user, UTC day and language, so a Streak per language stays
    possible; the Streak itself counts distinct days. No foreign key to
    `drafts`, so it outlives the Draft purge (learning plan L13).
    """

    __tablename__ = "practice_days"

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    day: Mapped[date] = mapped_column(Date, primary_key=True)
    language: Mapped[Language] = mapped_column(String(5), primary_key=True)
