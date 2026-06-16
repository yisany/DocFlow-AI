from pathlib import Path

from api_test_utils import clear_overrides, make_api_client, seed_document, seed_parse_job
from docflow_shared import JobStatus


def test_create_parse_job_api_enqueues_job_id(tmp_path: Path) -> None:
    client, session_factory, enqueued = make_api_client(tmp_path)
    document = seed_document(session_factory)
    try:
        response = client.post(f"/api/documents/{document.id}/parse")
    finally:
        clear_overrides()

    assert response.status_code == 202
    body = response.json()
    assert body["status"] == "uploaded"
    assert enqueued == [body["id"]]


def test_get_parse_job_returns_status_and_progress(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    document = seed_document(session_factory)
    job = seed_parse_job(session_factory, document, JobStatus.FAILED)
    try:
        response = client.get(f"/api/parse-jobs/{job.id}")
    finally:
        clear_overrides()

    assert response.status_code == 200
    assert response.json()["status"] == "failed"


def test_retry_parse_job_rejects_non_failed_job(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    document = seed_document(session_factory)
    job = seed_parse_job(session_factory, document, JobStatus.PARSING)
    try:
        response = client.post(f"/api/parse-jobs/{job.id}/retry")
    finally:
        clear_overrides()

    assert response.status_code == 409
    assert response.json()["detail"]["error"]["code"] == "parse_job_not_retryable"
