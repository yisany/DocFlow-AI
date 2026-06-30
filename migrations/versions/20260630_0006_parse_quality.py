"""persist parse quality reports and pipeline errors

Revision ID: 20260630_0006
Revises: 20260629_0005
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260630_0006"
down_revision: str | None = "20260629_0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("parse_jobs", sa.Column("quality_report", sa.JSON(), nullable=True))
    op.add_column("parse_jobs", sa.Column("pipeline_error", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("parse_jobs", "pipeline_error")
    op.drop_column("parse_jobs", "quality_report")
