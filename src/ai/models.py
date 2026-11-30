from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.ai.constants import CEFRLevel, Language, PatternCode
from src.database import Base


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
