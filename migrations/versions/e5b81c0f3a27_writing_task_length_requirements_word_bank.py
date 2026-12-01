"""writing_tasks: Task length, Requirements and Word bank (learning plan L21-L23)

Revision ID: e5b81c0f3a27
Revises: 6fdea7aae48d
Create Date: 2026-12-01

Nullable columns only, so the previous revision keeps working (expand/contract).
Tasks stored before this revision keep null in all three.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "e5b81c0f3a27"
down_revision: str | Sequence[str] | None = "6fdea7aae48d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "writing_tasks", sa.Column("task_length", sa.String(length=10), nullable=True)
    )
    op.add_column(
        "writing_tasks",
        sa.Column(
            "requirements", postgresql.JSONB(astext_type=sa.Text()), nullable=True
        ),
    )
    op.add_column(
        "writing_tasks",
        sa.Column("word_bank", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("writing_tasks", "word_bank")
    op.drop_column("writing_tasks", "requirements")
    op.drop_column("writing_tasks", "task_length")
