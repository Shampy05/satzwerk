"""mark an Invite as used, and allow Invites made from the shell

Revision ID: a7c41e2b9d63
Revises: 13aba08ce2a7
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "a7c41e2b9d63"
down_revision: str | Sequence[str] | None = "13aba08ce2a7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Expand only: nullable, so the previous revision keeps working.
    op.add_column(
        "invites", sa.Column("used_at", sa.DateTime(timezone=True), nullable=True)
    )
    # `src.auth.cli create-invite` makes Invites before any admin exists.
    op.alter_column("invites", "created_by", existing_type=sa.Integer(), nullable=True)


def downgrade() -> None:
    op.execute("DELETE FROM invites WHERE created_by IS NULL")
    op.alter_column("invites", "created_by", existing_type=sa.Integer(), nullable=False)
    op.drop_column("invites", "used_at")
