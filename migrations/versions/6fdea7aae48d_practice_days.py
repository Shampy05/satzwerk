"""practice_days: one row per learner, UTC day and language (L13)

Revision ID: 6fdea7aae48d
Revises: c426bf6c784f
Create Date: 2026-11-30

A new table only, so the previous revision keeps working (expand/contract).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "6fdea7aae48d"
down_revision: str | Sequence[str] | None = "c426bf6c784f"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "practice_days",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("day", sa.Date(), nullable=False),
        sa.Column("language", sa.String(length=5), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "day", "language"),
    )


def downgrade() -> None:
    op.drop_table("practice_days")
