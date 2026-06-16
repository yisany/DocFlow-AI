import pytest
from docflow_api.db import Base, Document, DocumentVersion, ParseJob
from docflow_api.services import ParseJobNotRetryableError, create_parse_job, retry_parse_job
from docflow_shared import JobStatus
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


def test_create_parse_job_returns_existing_active_job_without_enqueueing_again() -> None:
    session_factory = create_session_factory()
    document_version_id, active_job_id = seed_document_version_with_job(
        session_factory,
        JobStatus.UPLOADED,
    )
    enqueued: list[str] = []

    with session_factory() as session:
        job = create_parse_job(session, document_version_id, enqueued.append)

    assert job.id == active_job_id
    assert enqueued == []


def test_retry_parse_job_creates_new_job_for_failed_job() -> None:
    session_factory = create_session_factory()
    _, failed_job_id = seed_document_version_with_job(session_factory, JobStatus.FAILED)
    enqueued: list[str] = []

    with session_factory() as session:
        retry_job = retry_parse_job(session, failed_job_id, enqueued.append)

    assert retry_job.id != failed_job_id
    assert retry_job.status == JobStatus.UPLOADED
    assert enqueued == [retry_job.id]


def test_retry_parse_job_rejects_non_failed_job() -> None:
    session_factory = create_session_factory()
    _, active_job_id = seed_document_version_with_job(session_factory, JobStatus.PARSING)

    with session_factory() as session:
        with pytest.raises(ParseJobNotRetryableError, match="not retryable"):
            retry_parse_job(session, active_job_id, lambda job_id: None)


def test_retry_parse_job_reuses_active_retry_job() -> None:
    session_factory = create_session_factory()
    document_version_id, failed_job_id = seed_document_version_with_job(
        session_factory,
        JobStatus.FAILED,
    )
    active_retry_id = seed_parse_job(session_factory, document_version_id, JobStatus.UPLOADED)
    enqueued: list[str] = []

    with session_factory() as session:
        retry_job = retry_parse_job(session, failed_job_id, enqueued.append)

    assert retry_job.id == active_retry_id
    assert enqueued == []


def create_session_factory() -> sessionmaker[Session]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)


def seed_document_version_with_job(
    session_factory: sessionmaker[Session],
    status: JobStatus,
) -> tuple[str, str]:
    with session_factory() as session:
        document = Document(title="Manual")
        version = DocumentVersion(
            version_number=1,
            original_filename="manual.docx",
            storage_key="documents/manual.docx",
            file_size_bytes=100,
        )
        job = ParseJob(status=status)
        version.parse_jobs.append(job)
        document.versions.append(version)
        session.add(document)
        session.commit()
        return version.id, job.id


def seed_parse_job(
    session_factory: sessionmaker[Session],
    document_version_id: str,
    status: JobStatus,
) -> str:
    with session_factory() as session:
        job = ParseJob(document_version_id=document_version_id, status=status)
        session.add(job)
        session.commit()
        return job.id
