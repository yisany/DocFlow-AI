from uuid import uuid4

from docflow_shared import (
    ArtifactKind,
    DocumentStatus,
    IndexingStatus,
    JobStatus,
    MessageRole,
    MessageStatus,
)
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
    citations: Mapped[list["MessageCitation"]] = relationship(back_populates="document")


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
    citations: Mapped[list["MessageCitation"]] = relationship(back_populates="document_version")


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
    routing_overrides: Mapped[dict | None] = mapped_column(JSON)
    routing_snapshot: Mapped[dict | None] = mapped_column(JSON)
    quality_report: Mapped[dict | None] = mapped_column(JSON)
    pipeline_error: Mapped[dict | None] = mapped_column(JSON)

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
    status: Mapped[str] = mapped_column(String(32), nullable=False, default=IndexingStatus.UNSTART)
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


class Conversation(TimestampMixin, Base):
    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    title: Mapped[str | None] = mapped_column(String(255))
    ragflow_dataset_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)

    messages: Mapped[list["Message"]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="Message.created_at",
    )


class Message(TimestampMixin, Base):
    __tablename__ = "messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    conversation_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(String(32), nullable=False, default=MessageRole.USER)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default=MessageStatus.COMPLETED)
    error_message: Mapped[str | None] = mapped_column(Text)

    conversation: Mapped[Conversation] = relationship(back_populates="messages")
    citations: Mapped[list["MessageCitation"]] = relationship(
        back_populates="message",
        cascade="all, delete-orphan",
        order_by="MessageCitation.rank",
    )


class MessageCitation(TimestampMixin, Base):
    __tablename__ = "message_citations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    message_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("messages.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    document_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("documents.id", ondelete="SET NULL"),
        index=True,
    )
    document_version_id: Mapped[str | None] = mapped_column(
        String(36),
        ForeignKey("document_versions.id", ondelete="SET NULL"),
        index=True,
    )
    document_title: Mapped[str | None] = mapped_column(String(255))
    section_title: Mapped[str | None] = mapped_column(String(255))
    chunk_id: Mapped[str | None] = mapped_column(String(128))
    excerpt: Mapped[str | None] = mapped_column(Text)
    rank: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    source_snapshot: Mapped[dict | None] = mapped_column(JSON)

    message: Mapped[Message] = relationship(back_populates="citations")
    document: Mapped[Document | None] = relationship(back_populates="citations")
    document_version: Mapped[DocumentVersion | None] = relationship(back_populates="citations")
