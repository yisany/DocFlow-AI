from pathlib import Path

import pytest
from docflow_api.config import Settings
from docflow_api.db import Base, Document, DocumentVersion, IndexingRecord, ParseArtifact, ParseJob
from docflow_shared import ArtifactKind, IndexingStatus, JobStatus
from docflow_storage import LocalFileStorage
from docflow_worker.tasks.indexing import (
    IndexingWorkerError,
    process_document_indexing,
    schedule_follow_up_indexing_sync,
    status_from_remote_document,
    sync_indexing_record,
    sync_indexing_record_task,
)
from ragflow_client import DocumentResponse, RagflowServerError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


class FakeRagflowClient:
    def __init__(self, *, fail_upload: bool = False, remote_status: str = "YELLOW") -> None:
        self.fail_upload = fail_upload
        self.remote_status = remote_status
        self.uploads: list[tuple[str, Path]] = []
        self.started_parsing: list[tuple[str, list[str]]] = []
        self.closed = False

    def upload_document(self, dataset_id: str, file_path: Path, **kwargs):
        if self.fail_upload:
            raise RagflowServerError("remote unavailable")
        self.uploads.append((dataset_id, file_path))
        return document_response(status="YELLOW")

    def start_parsing(self, dataset_id: str, document_ids: list[str]) -> None:
        self.started_parsing.append((dataset_id, document_ids))

    def get_document(self, dataset_id: str, document_id: str):
        return document_response(document_id=document_id, status=self.remote_status)

    def close(self) -> None:
        self.closed = True


def test_process_document_indexing_uploads_markdown_and_saves_remote_id(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    settings = Settings(
        storage_root=tmp_path,
        ragflow_default_dataset_id="dataset-1",
        _env_file=None,
    )
    version_id = seed_parsed_version(session_factory, tmp_path)
    client = FakeRagflowClient()

    record = process_document_indexing(
        version_id,
        session_factory=session_factory,
        settings=settings,
        client=client,
    )

    assert record.status == IndexingStatus.PARSING
    assert record.ragflow_dataset_id == "dataset-1"
    assert record.ragflow_document_id == "doc-1"
    assert record.external_status == "YELLOW"
    assert client.uploads[0][0] == "dataset-1"
    assert client.uploads[0][1].name == "MDU-006_螺旋风管安装.ragflow.md"
    assert client.started_parsing == [("dataset-1", ["doc-1"])]


def test_process_document_indexing_marks_failed_on_remote_error(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    settings = Settings(
        storage_root=tmp_path,
        ragflow_default_dataset_id="dataset-1",
        _env_file=None,
    )
    version_id = seed_parsed_version(session_factory, tmp_path)

    record = process_document_indexing(
        version_id,
        session_factory=session_factory,
        settings=settings,
        client=FakeRagflowClient(fail_upload=True),
    )

    assert record.status == IndexingStatus.FAILED
    assert record.error_message == "remote unavailable"
    assert "dataset-1" not in (record.error_message or "")


def test_sync_indexing_record_updates_ready_status(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    settings = Settings(storage_root=tmp_path, _env_file=None)
    record_id = seed_indexing_record(session_factory)

    record = sync_indexing_record(
        record_id,
        session_factory=session_factory,
        settings=settings,
        client=FakeRagflowClient(remote_status="GREEN"),
    )

    assert record.status == IndexingStatus.READY
    assert record.external_status == "GREEN"
    assert record.external_status_snapshot["progress"] == 1.0
    assert record.error_message is None


def test_sync_indexing_record_updates_failed_status(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    settings = Settings(storage_root=tmp_path, _env_file=None)
    record_id = seed_indexing_record(session_factory)

    record = sync_indexing_record(
        record_id,
        session_factory=session_factory,
        settings=settings,
        client=FakeRagflowClient(remote_status="RED"),
    )

    assert record.status == IndexingStatus.FAILED
    assert record.error_message == "RAGFlow document failed"


def test_sync_indexing_record_sets_error_for_fail_status(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    settings = Settings(storage_root=tmp_path, _env_file=None)
    record_id = seed_indexing_record(session_factory)

    record = sync_indexing_record(
        record_id,
        session_factory=session_factory,
        settings=settings,
        client=FakeRagflowClient(remote_status="FAIL"),
    )

    assert record.status == IndexingStatus.FAILED
    assert record.error_message == "RAGFlow document failed"


def test_sync_indexing_record_requires_remote_document_id(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    settings = Settings(storage_root=tmp_path, _env_file=None)
    record_id = seed_indexing_record(session_factory, ragflow_document_id=None)

    with pytest.raises(IndexingWorkerError, match="no RAGFlow document id"):
        sync_indexing_record(
            record_id,
            session_factory=session_factory,
            settings=settings,
            client=FakeRagflowClient(),
        )


@pytest.mark.parametrize(
    ("remote_status", "expected"),
    [
        ("GREEN", IndexingStatus.READY),
        ("DONE", IndexingStatus.READY),
        ("RED", IndexingStatus.FAILED),
        ("FAIL", IndexingStatus.FAILED),
        ("YELLOW", IndexingStatus.INDEXING),
        ("RUNNING", IndexingStatus.INDEXING),
        ("UNSTART", IndexingStatus.INDEXING),
        ("UNKNOWN", IndexingStatus.INDEXING),
    ],
)
def test_status_from_remote_document(remote_status: str, expected: IndexingStatus) -> None:
    assert status_from_remote_document(remote_status) == expected


def test_schedule_follow_up_indexing_sync_for_active_record(monkeypatch) -> None:
    scheduled: list[dict[str, object]] = []

    def fake_apply_async(*, args, countdown):
        scheduled.append({"args": args, "countdown": countdown})

    monkeypatch.setattr(sync_indexing_record_task, "apply_async", fake_apply_async)
    record = IndexingRecord(
        id="record-1",
        status=IndexingStatus.INDEXING,
        ragflow_document_id="doc-1",
    )

    schedule_follow_up_indexing_sync(record, countdown=7)

    assert scheduled == [{"args": ["record-1"], "countdown": 7}]


@pytest.mark.parametrize("status", [IndexingStatus.READY, IndexingStatus.FAILED])
def test_schedule_follow_up_indexing_sync_skips_terminal_records(monkeypatch, status) -> None:
    scheduled: list[dict[str, object]] = []

    def fake_apply_async(*, args, countdown):
        scheduled.append({"args": args, "countdown": countdown})

    monkeypatch.setattr(sync_indexing_record_task, "apply_async", fake_apply_async)
    record = IndexingRecord(
        id="record-1",
        status=status,
        ragflow_document_id="doc-1",
    )

    schedule_follow_up_indexing_sync(record, countdown=7)

    assert scheduled == []


def create_session_factory() -> sessionmaker[Session]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)


def seed_parsed_version(session_factory: sessionmaker[Session], storage_root: Path) -> str:
    storage = LocalFileStorage(storage_root)
    storage.write_bytes("parse_jobs/job-1/MDU-006_螺旋风管安装.md", b"# Manual")
    storage.write_bytes("parse_jobs/job-1/MDU-006_螺旋风管安装.ragflow.md", b"# RAGFlow")
    with session_factory() as session:
        document = Document(title="Manual")
        version = DocumentVersion(
            version_number=1,
            original_filename="manual.docx",
            storage_key="documents/manual.docx",
            file_size_bytes=100,
        )
        job = ParseJob(status=JobStatus.PARSED, progress_percent=100)
        job.artifacts.append(
            ParseArtifact(
                artifact_kind=ArtifactKind.MARKDOWN,
                filename="MDU-006_螺旋风管安装.md",
                storage_key="parse_jobs/job-1/MDU-006_螺旋风管安装.md",
                file_size_bytes=8,
                content_type="text/markdown",
            )
        )
        job.artifacts.append(
            ParseArtifact(
                artifact_kind=ArtifactKind.MARKDOWN,
                filename="MDU-006_螺旋风管安装.ragflow.md",
                storage_key="parse_jobs/job-1/MDU-006_螺旋风管安装.ragflow.md",
                file_size_bytes=9,
                content_type="text/markdown",
            )
        )
        version.parse_jobs.append(job)
        document.versions.append(version)
        session.add(document)
        session.commit()
        return version.id


def seed_indexing_record(
    session_factory: sessionmaker[Session],
    *,
    ragflow_document_id: str | None = "doc-1",
) -> str:
    with session_factory() as session:
        document = Document(title="Manual")
        version = DocumentVersion(
            version_number=1,
            original_filename="manual.docx",
            storage_key="documents/manual.docx",
            file_size_bytes=100,
        )
        record = IndexingRecord(
            status=IndexingStatus.PARSING,
            ragflow_dataset_id="dataset-1",
            ragflow_document_id=ragflow_document_id,
        )
        version.indexing_records.append(record)
        document.versions.append(version)
        session.add(document)
        session.commit()
        return record.id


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
