from collections.abc import Iterator
from pathlib import Path

from docflow_api.config import Settings
from docflow_api.db import (
    Base,
    Document,
    DocumentVersion,
    IndexingRecord,
    ParseArtifact,
    ParseJob,
    get_db_session,
)
from docflow_api.dependencies import (
    get_api_settings,
    get_enqueue_indexing_record,
    get_enqueue_indexing_sync,
    get_enqueue_parse_job,
)
from docflow_api.main import app
from docflow_shared import ArtifactKind, IndexingStatus, JobStatus
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool


def make_api_client(
    tmp_path: Path, *, max_upload_bytes: int = 1024
) -> tuple[TestClient, sessionmaker[Session], list[str]]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    settings = Settings(
        storage_root=tmp_path / "storage",
        max_upload_bytes=max_upload_bytes,
        ragflow_default_dataset_id="dataset-1",
        _env_file=None,
    )
    enqueued: list[str] = []

    def override_session() -> Iterator[Session]:
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = override_session
    app.dependency_overrides[get_api_settings] = lambda: settings
    app.dependency_overrides[get_enqueue_parse_job] = lambda: enqueued.append
    app.dependency_overrides[get_enqueue_indexing_record] = lambda: enqueued.append
    app.dependency_overrides[get_enqueue_indexing_sync] = lambda: enqueued.append

    return TestClient(app), session_factory, enqueued


def clear_overrides() -> None:
    app.dependency_overrides.clear()


def seed_document(session_factory: sessionmaker[Session], title: str = "Manual") -> Document:
    with session_factory() as session:
        document = Document(title=title)
        version = DocumentVersion(
            version_number=1,
            original_filename=f"{title}.docx",
            storage_key=f"documents/{title}.docx",
            file_size_bytes=100,
            content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )
        document.versions.append(version)
        session.add(document)
        session.commit()
        return document


def seed_parse_job(
    session_factory: sessionmaker[Session],
    document: Document,
    status: JobStatus = JobStatus.UPLOADED,
) -> ParseJob:
    with session_factory() as session:
        version = session.merge(document).versions[0]
        job = ParseJob(document_version_id=version.id, status=status, progress_percent=25)
        session.add(job)
        session.commit()
        return job


def seed_artifact(
    session_factory: sessionmaker[Session],
    job: ParseJob,
    storage_key: str,
    filename: str = "manual.md",
    artifact_kind: ArtifactKind = ArtifactKind.MARKDOWN,
    content_type: str = "text/markdown",
) -> ParseArtifact:
    with session_factory() as session:
        artifact = ParseArtifact(
            parse_job_id=job.id,
            artifact_kind=artifact_kind,
            filename=filename,
            storage_key=storage_key,
            file_size_bytes=7,
            content_type=content_type,
        )
        session.add(artifact)
        session.commit()
        return artifact


def seed_indexing_record(
    session_factory: sessionmaker[Session],
    document: Document,
    status: IndexingStatus = IndexingStatus.FAIL,
) -> IndexingRecord:
    with session_factory() as session:
        version = session.merge(document).versions[0]
        record = IndexingRecord(
            document_version_id=version.id,
            status=status,
            ragflow_dataset_id="dataset-1",
            ragflow_document_id="doc-1",
            external_status="RED" if status == IndexingStatus.FAIL else "YELLOW",
            error_message="remote unavailable" if status == IndexingStatus.FAIL else None,
        )
        session.add(record)
        session.commit()
        return record
