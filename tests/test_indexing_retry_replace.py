from pathlib import Path

import pytest
from docflow_api.config import Settings
from docflow_api.db import Base, Document, DocumentVersion, IndexingRecord, ParseArtifact, ParseJob
from docflow_api.services.indexing_records import (
    IndexingRecordServiceError,
    can_retry_indexing_record,
    prepare_indexing_retry,
)
from docflow_shared import ArtifactKind, IndexingStatus, JobStatus
from docflow_storage import LocalFileStorage
from docflow_worker.tasks.indexing import replace_document_version_indexing, retry_indexing_record
from ragflow_client import DocumentResponse, RagflowServerError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


class FakeRagflowClient:
    def __init__(self, *, fail_upload: bool = False, document_id: str = "doc-new") -> None:
        self.fail_upload = fail_upload
        self.document_id = document_id
        self.uploads: list[tuple[str, Path]] = []
        self.started_parsing: list[tuple[str, list[str]]] = []
        self.closed = False

    def upload_document(self, dataset_id: str, file_path: Path, **kwargs):
        if self.fail_upload:
            raise RagflowServerError("remote unavailable")
        self.uploads.append((dataset_id, file_path))
        return document_response(document_id=self.document_id, status="YELLOW")

    def start_parsing(self, dataset_id: str, document_ids: list[str]) -> None:
        self.started_parsing.append((dataset_id, document_ids))

    def get_document(self, dataset_id: str, document_id: str):
        return document_response(document_id=document_id, status="GREEN")

    def close(self) -> None:
        self.closed = True


def test_prepare_indexing_retry_increments_count_and_clears_remote_state() -> None:
    session_factory = create_session_factory()
    record_id = seed_failed_indexing_record(session_factory)

    with session_factory() as session:
        record = prepare_indexing_retry(session, record_id)

        assert record.status == IndexingStatus.SUBMITTING
        assert record.retry_count == 1
        assert record.ragflow_document_id is None
        assert record.external_status is None
        assert record.external_status_snapshot is None
        assert record.error_message is None
        assert record.is_current is True
        assert record.replaced_by_record_id is None


def test_prepare_indexing_retry_rejects_non_failed_record() -> None:
    session_factory = create_session_factory()
    record_id = seed_failed_indexing_record(session_factory, status=IndexingStatus.PARSING)

    with session_factory() as session:
        record = session.get(IndexingRecord, record_id)
        assert record is not None
        assert can_retry_indexing_record(record) is False

        with pytest.raises(IndexingRecordServiceError, match="only failed"):
            prepare_indexing_retry(session, record_id)


def test_prepare_indexing_retry_rejects_exhausted_record() -> None:
    session_factory = create_session_factory()
    record_id = seed_failed_indexing_record(session_factory, retry_count=3)

    with session_factory() as session:
        with pytest.raises(IndexingRecordServiceError, match="limit exceeded"):
            prepare_indexing_retry(session, record_id)


def test_retry_indexing_record_reuses_failed_record(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    settings = Settings(
        storage_root=tmp_path,
        ragflow_default_dataset_id="dataset-1",
        _env_file=None,
    )
    record_id = seed_failed_indexing_record(session_factory, storage_root=tmp_path)
    client = FakeRagflowClient(document_id="doc-retry")

    record = retry_indexing_record(
        record_id,
        session_factory=session_factory,
        settings=settings,
        client=client,
    )

    assert record.id == record_id
    assert record.status == IndexingStatus.PARSING
    assert record.retry_count == 1
    assert record.ragflow_document_id == "doc-retry"
    assert record.error_message is None
    assert client.uploads[0][0] == "dataset-1"
    assert client.started_parsing == [("dataset-1", ["doc-retry"])]

    with pytest.raises(IndexingRecordServiceError, match="only failed"):
        retry_indexing_record(
            record_id,
            session_factory=session_factory,
            settings=settings,
            client=FakeRagflowClient(document_id="doc-duplicate"),
        )


def test_replace_document_version_indexing_supersedes_old_current_record(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    settings = Settings(
        storage_root=tmp_path,
        ragflow_default_dataset_id="dataset-1",
        _env_file=None,
    )
    old_record_id, new_version_id = seed_document_with_old_and_new_versions(
        session_factory,
        tmp_path,
    )

    record = replace_document_version_indexing(
        new_version_id,
        session_factory=session_factory,
        settings=settings,
        client=FakeRagflowClient(document_id="doc-v2"),
    )

    assert record.status == IndexingStatus.PARSING
    assert record.is_current is True
    assert record.ragflow_document_id == "doc-v2"
    with session_factory() as session:
        old_record = session.get(IndexingRecord, old_record_id)
        assert old_record is not None
        assert old_record.status == IndexingStatus.SUPERSEDED
        assert old_record.is_current is False
        assert old_record.replaced_by_record_id == record.id


def test_replace_document_version_indexing_does_not_supersede_on_upload_failure(
    tmp_path: Path,
) -> None:
    session_factory = create_session_factory()
    settings = Settings(
        storage_root=tmp_path,
        ragflow_default_dataset_id="dataset-1",
        _env_file=None,
    )
    old_record_id, new_version_id = seed_document_with_old_and_new_versions(
        session_factory,
        tmp_path,
    )

    record = replace_document_version_indexing(
        new_version_id,
        session_factory=session_factory,
        settings=settings,
        client=FakeRagflowClient(fail_upload=True),
    )

    assert record.status == IndexingStatus.FAILED
    with session_factory() as session:
        old_record = session.get(IndexingRecord, old_record_id)
        assert old_record is not None
        assert old_record.status == IndexingStatus.READY
        assert old_record.is_current is True
        assert old_record.replaced_by_record_id is None


def create_session_factory() -> sessionmaker[Session]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)


def seed_failed_indexing_record(
    session_factory: sessionmaker[Session],
    *,
    storage_root: Path | None = None,
    status: IndexingStatus = IndexingStatus.FAILED,
    retry_count: int = 0,
) -> str:
    with session_factory() as session:
        version = parsed_document_version(storage_root)
        record = IndexingRecord(
            status=status,
            ragflow_dataset_id="dataset-1",
            ragflow_document_id="doc-old",
            external_status="RED",
            external_status_snapshot={"status": "RED"},
            error_message="remote unavailable",
            retry_count=retry_count,
        )
        version.indexing_records.append(record)
        document = Document(title="Manual")
        document.versions.append(version)
        session.add(document)
        session.commit()
        return record.id


def seed_document_with_old_and_new_versions(
    session_factory: sessionmaker[Session],
    storage_root: Path,
) -> tuple[str, str]:
    with session_factory() as session:
        old_version = parsed_document_version(
            storage_root,
            version_number=1,
            filename="manual-v1.md",
        )
        old_record = IndexingRecord(
            status=IndexingStatus.READY,
            ragflow_dataset_id="dataset-1",
            ragflow_document_id="doc-v1",
            is_current=True,
        )
        old_version.indexing_records.append(old_record)
        new_version = parsed_document_version(
            storage_root,
            version_number=2,
            filename="manual-v2.md",
        )
        document = Document(title="Manual")
        document.versions.extend([old_version, new_version])
        session.add(document)
        session.commit()
        return old_record.id, new_version.id


def parsed_document_version(
    storage_root: Path | None,
    *,
    version_number: int = 1,
    filename: str = "manual.md",
) -> DocumentVersion:
    storage_key = f"parse_jobs/job-{version_number}/{filename}"
    if storage_root is not None:
        LocalFileStorage(storage_root).write_bytes(storage_key, b"# Manual")
    version = DocumentVersion(
        version_number=version_number,
        original_filename="manual.docx",
        storage_key=f"documents/manual-{version_number}.docx",
        file_size_bytes=100,
    )
    job = ParseJob(status=JobStatus.PARSED, progress_percent=100)
    job.artifacts.append(
        ParseArtifact(
            artifact_kind=ArtifactKind.MARKDOWN,
            filename=filename,
            storage_key=storage_key,
            file_size_bytes=8,
            content_type="text/markdown",
        )
    )
    version.parse_jobs.append(job)
    return version


def document_response(document_id: str = "doc-1", status: str = "YELLOW") -> DocumentResponse:
    return DocumentResponse(
        id=document_id,
        name="manual.md",
        size=8,
        status=status,
        chunk_count=1 if status == "GREEN" else 0,
        progress=1.0 if status == "GREEN" else 0.5,
        created_at="2026-06-17T00:00:00Z",
    )
