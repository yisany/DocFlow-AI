from uuid import uuid4

from docflow_shared import ArtifactKind, DocumentStatus, IndexingStatus, JobStatus
from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from docflow_api.db.base import Base, TimestampMixin


def new_id() -> str:
    return str(uuid4())


class Document(TimestampMixin, Base):
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default=DocumentStatus.UPLOADED)

    versions: Mapped[list["DocumentVersion"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
        order_by="DocumentVersion.version_number",
    )


class DocumentVersion(TimestampMixin, Base):
    __tablename__ = "document_versions"
    __table_args__ = (
        UniqueConstraint("document_id", "version_number", name="uq_document_versions_number"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    document_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(512), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    content_type: Mapped[str | None] = mapped_column(String(120))
    checksum_sha256: Mapped[str | None] = mapped_column(String(64))

    document: Mapped[Document] = relationship(back_populates="versions")
    parse_jobs: Mapped[list["ParseJob"]] = relationship(
        back_populates="document_version",
        cascade="all, delete-orphan",
        order_by="ParseJob.created_at",
    )
    indexing_records: Mapped[list["IndexingRecord"]] = relationship(
        back_populates="document_version",
        cascade="all, delete-orphan",
        order_by="IndexingRecord.created_at",
    )


class ParseJob(TimestampMixin, Base):
    __tablename__ = "parse_jobs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    document_version_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("document_versions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False, default=JobStatus.UPLOADED)
    progress_percent: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_message: Mapped[str | None] = mapped_column(Text)

    document_version: Mapped[DocumentVersion] = relationship(back_populates="parse_jobs")
    artifacts: Mapped[list["ParseArtifact"]] = relationship(
        back_populates="parse_job",
        cascade="all, delete-orphan",
        order_by="ParseArtifact.created_at",
    )


class ParseArtifact(TimestampMixin, Base):
    __tablename__ = "parse_artifacts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    parse_job_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("parse_jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    artifact_kind: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default=ArtifactKind.OTHER,
    )
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(512), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    content_type: Mapped[str | None] = mapped_column(String(120))

    parse_job: Mapped[ParseJob] = relationship(back_populates="artifacts")


class IndexingRecord(TimestampMixin, Base):
    __tablename__ = "indexing_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    document_version_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("document_versions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False, default=IndexingStatus.PENDING)
    ragflow_dataset_id: Mapped[str] = mapped_column(String(128), nullable=False)
    ragflow_document_id: Mapped[str | None] = mapped_column(String(128))
    ragflow_job_id: Mapped[str | None] = mapped_column(String(128))
    external_status: Mapped[str | None] = mapped_column(String(64))
    external_status_snapshot: Mapped[dict | None] = mapped_column(JSON)
    error_message: Mapped[str | None] = mapped_column(Text)
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_current: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    replaced_by_record_id: Mapped[str | None] = mapped_column(String(36))

    document_version: Mapped[DocumentVersion] = relationship(back_populates="indexing_records")
