"""writing tasks and the draft link (storage only)

Revision ID: 13aba08ce2a7
Revises: 15fc7dce4370
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "13aba08ce2a7"
down_revision: str | Sequence[str] | None = "15fc7dce4370"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

DRAFTS_WRITING_TASK_FK = "drafts_writing_task_id_fkey"


def upgrade() -> None:
    op.create_table(
        "writing_tasks",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("language", sa.String(length=5), nullable=False),
        sa.Column("cefr_level", sa.String(length=5), nullable=False),
        sa.Column("scenario", sa.Text(), nullable=False),
        sa.Column(
            "target_patterns", postgresql.ARRAY(sa.String(length=20)), nullable=False
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_writing_tasks_created_at"),
        "writing_tasks",
        ["created_at"],
        unique=False,
    )
    op.create_index(
        op.f("ix_writing_tasks_user_id"), "writing_tasks", ["user_id"], unique=False
    )

    op.add_column("drafts", sa.Column("writing_task_id", sa.Integer(), nullable=True))
    op.create_index(
        op.f("ix_drafts_writing_task_id"), "drafts", ["writing_task_id"], unique=False
    )
    op.create_foreign_key(
        DRAFTS_WRITING_TASK_FK,
        "drafts",
        "writing_tasks",
        ["writing_task_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(DRAFTS_WRITING_TASK_FK, "drafts", type_="foreignkey")
    op.drop_index(op.f("ix_drafts_writing_task_id"), table_name="drafts")
    op.drop_column("drafts", "writing_task_id")
    op.drop_index(op.f("ix_writing_tasks_user_id"), table_name="writing_tasks")
    op.drop_index(op.f("ix_writing_tasks_created_at"), table_name="writing_tasks")
    op.drop_table("writing_tasks")
