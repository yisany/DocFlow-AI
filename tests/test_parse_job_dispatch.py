
import pytest
from docflow_api.db import Base, Document, DocumentVersion, ParseJob
from docflow_api.services import ParseJobDispatchError, create_parse_job
from docflow_shared import JobStatus
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


def test_create_parse_job_commits_before_enqueue() -> None:
    session_factory = create_session_factory()
    document_version_id = seed_document_version(session_factory)
    enqueued: list[str] = []

    with session_factory() as session:
        job = create_parse_job(session, document_version_id, enqueued.append)

    assert enqueued == [job.id]
    with session_factory() as session:
        persisted = session.get(ParseJob, job.id)
        assert persisted is not None
        assert persisted.status == JobStatus.UPLOADED


def test_create_parse_job_marks_job_failed_when_enqueue_fails() -> None:
    session_factory = create_session_factory()
    document_version_id = seed_document_version(session_factory)

    def fail_enqueue(parse_job_id: str) -> None:
        raise RuntimeError("broker unavailable")

    with session_factory() as session:
        with pytest.raises(ParseJobDispatchError, match="broker unavailable"):
            create_parse_job(session, document_version_id, fail_enqueue)

    with session_factory() as session:
        job = session.query(ParseJob).one()
        assert job.status == JobStatus.FAILED
        assert job.error_message == "RuntimeError: broker unavailable"


def test_create_parse_job_rejects_missing_document_version() -> None:
    session_factory = create_session_factory()

    with session_factory() as session:
        with pytest.raises(ParseJobDispatchError, match="document version not found"):
            create_parse_job(session, "missing", lambda job_id: None)


def create_session_factory() -> sessionmaker[Session]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)


def seed_document_version(session_factory: sessionmaker[Session]) -> str:
    with session_factory() as session:
        document = Document(title="Manual")
        version = DocumentVersion(
            version_number=1,
            original_filename="manual.docx",
            storage_key="documents/manual.docx",
            file_size_bytes=100,
        )
        document.versions.append(version)
        session.add(document)
        session.commit()
        return version.id
