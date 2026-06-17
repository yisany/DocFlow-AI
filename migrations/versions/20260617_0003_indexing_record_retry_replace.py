"""add indexing retry and replacement fields

Revision ID: 20260617_0003
Revises: 20260617_0002
Create Date: 2026-06-17
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260617_0003"
down_revision: str | None = "20260617_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "indexing_records",
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "indexing_records",
        sa.Column("is_current", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.add_column(
        "indexing_records",
        sa.Column("replaced_by_record_id", sa.String(length=36), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("indexing_records", "replaced_by_record_id")
    op.drop_column("indexing_records", "is_current")
    op.drop_column("indexing_records", "retry_count")
