"""add parse job routing snapshot

Revision ID: 20260629_0005
Revises: 20260618_0004
Create Date: 2026-06-29
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260629_0005"
down_revision: str | None = "20260618_0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("parse_jobs", sa.Column("routing_overrides", sa.JSON(), nullable=True))
    op.add_column("parse_jobs", sa.Column("routing_snapshot", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("parse_jobs", "routing_snapshot")
    op.drop_column("parse_jobs", "routing_overrides")
