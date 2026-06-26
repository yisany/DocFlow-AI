from pathlib import Path

from api_test_utils import (
    clear_overrides,
    make_api_client,
    seed_document,
    seed_indexing_record,
)
from docflow_shared import IndexingStatus


def test_create_indexing_api_creates_record_and_enqueues(tmp_path: Path) -> None:
    client, session_factory, enqueued = make_api_client(tmp_path)
    document = seed_document(session_factory)
    version_id = document.versions[0].id
    try:
        response = client.post(f"/api/document-versions/{version_id}/indexing")
    finally:
        clear_overrides()

    assert response.status_code == 202
    body = response.json()
    assert body["document_version_id"] == version_id
    assert body["status"] == "running"
    assert body["ragflow_dataset_id"] == "dataset-1"
    assert body["retry_count"] == 0
    assert body["is_current"] is True
    assert enqueued == [body["id"]]


def test_create_indexing_api_reuses_active_record(tmp_path: Path) -> None:
    client, session_factory, enqueued = make_api_client(tmp_path)
    document = seed_document(session_factory)
    record = seed_indexing_record(session_factory, document, IndexingStatus.RUNNING)
    try:
        first = client.post(f"/api/document-versions/{document.versions[0].id}/indexing")
        second = client.post(f"/api/document-versions/{document.versions[0].id}/indexing")
    finally:
        clear_overrides()

    assert first.status_code == 202
    assert second.status_code == 202
    assert first.json()["id"] == record.id
    assert second.json()["id"] == record.id
    assert enqueued == []


def test_list_indexing_api_returns_records_for_version(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    document = seed_document(session_factory)
    record = seed_indexing_record(session_factory, document)
    try:
        response = client.get(f"/api/document-versions/{document.versions[0].id}/indexing")
    finally:
        clear_overrides()

    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["id"] == record.id
    assert body[0]["status"] == "fail"
    assert body[0]["error_message"] == "remote unavailable"


def test_retry_indexing_api_prepares_record_and_enqueues(tmp_path: Path) -> None:
    client, session_factory, enqueued = make_api_client(tmp_path)
    document = seed_document(session_factory)
    record = seed_indexing_record(session_factory, document)
    try:
        response = client.post(f"/api/indexing-records/{record.id}/retry")
    finally:
        clear_overrides()

    assert response.status_code == 202
    body = response.json()
    assert body["id"] == record.id
    assert body["status"] == "running"
    assert body["retry_count"] == 1
    assert body["ragflow_document_id"] is None
    assert body["error_message"] is None
    assert enqueued == [record.id]


def test_retry_indexing_api_rejects_non_failed_record(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    document = seed_document(session_factory)
    record = seed_indexing_record(session_factory, document, IndexingStatus.RUNNING)
    try:
        response = client.post(f"/api/indexing-records/{record.id}/retry")
    finally:
        clear_overrides()

    assert response.status_code == 409
    assert response.json()["detail"]["error"]["code"] == "indexing_record_not_retryable"


def test_sync_indexing_api_enqueues_sync_task(tmp_path: Path) -> None:
    client, session_factory, enqueued = make_api_client(tmp_path)
    document = seed_document(session_factory)
    record = seed_indexing_record(session_factory, document, IndexingStatus.RUNNING)
    try:
        response = client.post(f"/api/indexing-records/{record.id}/sync")
    finally:
        clear_overrides()

    assert response.status_code == 202
    assert response.json()["id"] == record.id
    assert enqueued == [record.id]


def test_create_indexing_api_returns_404_for_missing_version(tmp_path: Path) -> None:
    client, _, _ = make_api_client(tmp_path)
    try:
        response = client.post("/api/document-versions/missing/indexing")
    finally:
        clear_overrides()

    assert response.status_code == 404
    assert response.json()["detail"]["error"]["code"] == "document_version_not_found"
