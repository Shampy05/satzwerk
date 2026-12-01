"""writing_tasks: Text type (learning plan L30-L37)

Revision ID: f1a9c3e7d215
Revises: b3d7e19a4c52
Create Date: 2026-12-01

A nullable column only, so the previous revision keeps working (expand/contract).
Tasks stored before this revision keep null and show no Text type.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "f1a9c3e7d215"
down_revision: str | Sequence[str] | None = "b3d7e19a4c52"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "writing_tasks", sa.Column("text_type", sa.String(length=20), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("writing_tasks", "text_type")
