"""first_submission_stats: carryover rows with no text (ADR 0002)

Revision ID: c426bf6c784f
Revises: a7c41e2b9d63
Create Date: 2026-11-30

A new table only, so the previous revision keeps working (expand/contract).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "c426bf6c784f"
down_revision: str | Sequence[str] | None = "a7c41e2b9d63"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "first_submission_stats",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("language", sa.String(length=5), nullable=False),
        sa.Column("cefr_level", sa.String(length=5), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("word_count", sa.Integer(), nullable=False),
        sa.Column(
            "error_counts", postgresql.JSONB(astext_type=sa.Text()), nullable=False
        ),
        sa.Column("analyzer_version", sa.Integer(), nullable=False),
        sa.Column("answers_writing_task", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_first_submission_stats_user_language_time",
        "first_submission_stats",
        ["user_id", "language", "submitted_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_first_submission_stats_user_language_time",
        table_name="first_submission_stats",
    )
    op.drop_table("first_submission_stats")
