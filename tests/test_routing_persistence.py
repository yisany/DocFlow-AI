import json
from pathlib import Path

from api_test_utils import clear_overrides, make_api_client, seed_document
from docflow_api.config import Settings
from docflow_api.db import Base, Document, DocumentVersion, ParseJob
from docflow_api.services.parse_jobs import retry_parse_job
from docflow_shared import JobStatus
from docflow_worker.tasks.parse import process_parse_job
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker


def test_parse_job_api_validates_overrides_before_creation(tmp_path: Path) -> None:
    client, session_factory, enqueued = make_api_client(tmp_path)
    document = seed_document(session_factory)
    try:
        response = client.post(
            f"/api/documents/{document.id}/parse", json={"parser_id": "docx"}
        )
    finally:
        clear_overrides()

    assert response.status_code == 400
    error = response.json()["detail"]["error"]
    assert error["code"] == "routing_override_invalid"
    assert error["stage"] == "routing_failed"
    assert error["retryable"] is False
    assert error["user_action"] == "change_profile"
    assert enqueued == []
    with session_factory() as session:
        assert session.scalar(select(func.count(ParseJob.id))) == 0


def test_parse_job_api_persists_override_and_exposes_snapshot(tmp_path: Path) -> None:
    client, session_factory, enqueued = make_api_client(tmp_path)
    document = seed_document(session_factory)
    try:
        create_response = client.post(
            f"/api/documents/{document.id}/parse",
            json={"document_type": "generic", "profile": "generic"},
        )
        job_id = create_response.json()["id"]
        with session_factory() as session:
            job = session.get(ParseJob, job_id)
            assert job is not None
            assert job.routing_overrides["override_mode"] == "profile"
            job.routing_snapshot = {
                "schema_version": "1",
                "routing_decision": {"profile": "generic"},
            }
            session.commit()
        get_response = client.get(f"/api/parse-jobs/{job_id}")
    finally:
        clear_overrides()

    assert create_response.status_code == 202
    assert enqueued == [job_id]
    assert get_response.json()["routing_snapshot"]["routing_decision"]["profile"] == "generic"


def test_retry_copies_frozen_routing_snapshot() -> None:
    session_factory = create_session_factory()
    snapshot = {
        "schema_version": "1",
        "routing_decision": {"parser_id": "text", "profile": "generic"},
    }
    with session_factory() as session:
        document = Document(title="Notes")
        version = DocumentVersion(
            version_number=1,
            original_filename="notes.txt",
            storage_key="documents/notes.txt",
            file_size_bytes=5,
        )
        failed = ParseJob(
            status=JobStatus.FAIL,
            routing_overrides={"override_mode": "profile", "profile": "generic"},
            routing_snapshot=snapshot,
        )
        version.parse_jobs.append(failed)
        document.versions.append(version)
        session.add(document)
        session.commit()
        failed_id = failed.id

    enqueued: list[str] = []
    with session_factory() as session:
        retried = retry_parse_job(session, failed_id, enqueued.append)

    assert retried.routing_snapshot == snapshot
    assert retried.routing_overrides["profile"] == "generic"
    assert enqueued == [retried.id]


def test_worker_generates_complete_sanitized_snapshot(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    source = tmp_path / "documents" / "notes.txt"
    source.parent.mkdir(parents=True)
    source.write_text("Meeting notes", encoding="utf-8")
    with session_factory() as session:
        document = Document(title="Notes")
        version = DocumentVersion(
            version_number=1,
            original_filename="notes.txt",
            storage_key="documents/notes.txt",
            file_size_bytes=source.stat().st_size,
        )
        job = ParseJob(status=JobStatus.UPLOADED)
        version.parse_jobs.append(job)
        document.versions.append(version)
        session.add(document)
        session.commit()
        job_id = job.id

    process_parse_job(
        job_id,
        session_factory=session_factory,
        settings=Settings(storage_root=tmp_path, _env_file=None),
    )

    with session_factory() as session:
        job = session.get(ParseJob, job_id)
        assert job is not None
        snapshot = job.routing_snapshot
        assert snapshot is not None
        assert snapshot["routing_decision"]["parser_id"] == "text"
        assert snapshot["routing_decision"]["profile"] == "generic"
        assert snapshot["selected_parser_version"] == "1"
        assert snapshot["selected_processor_version"] == "1"
        assert snapshot["llm_adapter_version"] is None
        serialized = json.dumps(snapshot)
        assert "sampled_text" not in serialized
        assert "api_key" not in serialized


def create_session_factory() -> sessionmaker[Session]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)
