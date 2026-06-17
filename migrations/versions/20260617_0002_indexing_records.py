"""add indexing records

Revision ID: 20260617_0002
Revises: 20260616_0001
Create Date: 2026-06-17
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260617_0002"
down_revision: str | None = "20260616_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "indexing_records",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("document_version_id", sa.String(length=36), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("ragflow_dataset_id", sa.String(length=128), nullable=False),
        sa.Column("ragflow_document_id", sa.String(length=128), nullable=True),
        sa.Column("ragflow_job_id", sa.String(length=128), nullable=True),
        sa.Column("external_status", sa.String(length=64), nullable=True),
        sa.Column("external_status_snapshot", sa.JSON(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["document_version_id"],
            ["document_versions.id"],
            name=op.f("fk_indexing_records_document_version_id_document_versions"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_indexing_records")),
    )
    op.create_index(
        op.f("ix_indexing_records_document_version_id"),
        "indexing_records",
        ["document_version_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_indexing_records_document_version_id"), table_name="indexing_records")
    op.drop_table("indexing_records")
