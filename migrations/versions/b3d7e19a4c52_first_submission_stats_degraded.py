"""first_submission_stats.degraded: mark Degraded analyses (ADR 0008)

Revision ID: b3d7e19a4c52
Revises: e5b81c0f3a27
Create Date: 2026-12-01

A nullable column only, so the previous revision keeps working (expand/contract).
Rows stored before this revision keep null: whether they were degraded is unknown.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "b3d7e19a4c52"
down_revision: str | Sequence[str] | None = "e5b81c0f3a27"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "first_submission_stats", sa.Column("degraded", sa.Boolean(), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("first_submission_stats", "degraded")
