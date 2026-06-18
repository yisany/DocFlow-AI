from docflow_api.config import Settings
from docflow_api.db import (
    Base,
    Conversation,
    Document,
    DocumentVersion,
    Message,
    MessageCitation,
    ParseArtifact,
    ParseJob,
    get_engine,
)
from docflow_shared import ArtifactKind, DocumentStatus, JobStatus, MessageRole, MessageStatus
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker


def test_default_database_url_uses_sqlite() -> None:
    settings = Settings(_env_file=None)

    assert settings.database_url.startswith("sqlite:///")


def test_get_engine_creates_parent_directory_for_sqlite(tmp_path) -> None:
    db_path = tmp_path / "nested" / "docflow.sqlite3"
    settings = Settings(database_url=f"sqlite:///{db_path}")

    engine = get_engine(settings)

    assert db_path.parent.exists()
    engine.dispose()


def test_document_model_relationships_round_trip() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)

    with session_factory() as session:
        document = Document(title="Quality Manual", status=DocumentStatus.UPLOADED)
        version = DocumentVersion(
            version_number=1,
            original_filename="manual.docx",
            storage_key="documents/manual.docx",
            file_size_bytes=1024,
            content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        job = ParseJob(status=JobStatus.PARSING, progress_percent=25)
        artifact = ParseArtifact(
            artifact_kind=ArtifactKind.MARKDOWN,
            filename="manual.md",
            storage_key="artifacts/manual.md",
            file_size_bytes=256,
            content_type="text/markdown",
        )
        job.artifacts.append(artifact)
        version.parse_jobs.append(job)
        document.versions.append(version)
        session.add(document)
        session.commit()

        loaded = session.scalars(select(Document).where(Document.title == "Quality Manual")).one()

        assert loaded.status == DocumentStatus.UPLOADED
        assert loaded.versions[0].storage_key == "documents/manual.docx"
        assert loaded.versions[0].parse_jobs[0].status == JobStatus.PARSING
        assert loaded.versions[0].parse_jobs[0].artifacts[0].artifact_kind == ArtifactKind.MARKDOWN


def test_conversation_message_citation_relationships_round_trip() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)

    with session_factory() as session:
        document = Document(title="Quality Manual", status=DocumentStatus.PARSED)
        version = DocumentVersion(
            version_number=1,
            original_filename="manual.docx",
            storage_key="documents/manual.docx",
            file_size_bytes=1024,
            content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        document.versions.append(version)
        conversation = Conversation(title="Audit prep", ragflow_dataset_id="dataset-1")
        user_message = Message(
            role=MessageRole.USER,
            content="How should audits be prepared?",
            status=MessageStatus.COMPLETED,
        )
        assistant_message = Message(
            role=MessageRole.ASSISTANT,
            content="Prepare audit evidence.",
            status=MessageStatus.COMPLETED,
        )
        assistant_message.citations.append(
            MessageCitation(
                document=document,
                document_version=version,
                document_title=document.title,
                section_title="Audit",
                chunk_id="chunk-1",
                excerpt="Audit evidence requirements",
                rank=1,
                source_snapshot={"score": 0.91},
            )
        )
        conversation.messages.extend([user_message, assistant_message])
        session.add_all([document, conversation])
        session.commit()

        loaded = session.scalars(
            select(Conversation).where(Conversation.ragflow_dataset_id == "dataset-1")
        ).one()

        assert loaded.messages[0].role == MessageRole.USER
        assert loaded.messages[1].status == MessageStatus.COMPLETED
        assert loaded.messages[1].citations[0].document_title == "Quality Manual"
        assert loaded.messages[1].citations[0].source_snapshot == {"score": 0.91}
