from pathlib import Path

from api_test_utils import clear_overrides, make_api_client, seed_document, seed_parse_job
from docflow_api.db import Document


def test_list_documents_returns_paginated_documents(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    seed_document(session_factory, "First")
    seed_document(session_factory, "Second")
    try:
        response = client.get("/api/documents?page=1&page_size=1")
    finally:
        clear_overrides()

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert body["page"] == 1
    assert body["page_size"] == 1
    assert len(body["items"]) == 1


def test_get_document_detail_returns_versions(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    document = seed_document(session_factory, "Manual")
    try:
        response = client.get(f"/api/documents/{document.id}")
    finally:
        clear_overrides()

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == document.id
    assert body["versions"][0]["original_filename"] == "Manual.docx"


def test_get_document_detail_returns_404_for_missing_document(tmp_path: Path) -> None:
    client, _, _ = make_api_client(tmp_path)
    try:
        response = client.get("/api/documents/missing")
    finally:
        clear_overrides()

    assert response.status_code == 404
    assert response.json()["detail"]["error"]["code"] == "document_not_found"


def test_delete_document_removes_document(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    document = seed_document(session_factory, "Obsolete")
    try:
        response = client.delete(f"/api/documents/{document.id}")
        follow_up = client.get(f"/api/documents/{document.id}")
    finally:
        clear_overrides()

    assert response.status_code == 204
    assert follow_up.status_code == 404
    with session_factory() as session:
        assert session.get(Document, document.id) is None


def test_list_document_parse_jobs_returns_jobs(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    document = seed_document(session_factory)
    job = seed_parse_job(session_factory, document)
    try:
        response = client.get(f"/api/documents/{document.id}/parse-jobs")
    finally:
        clear_overrides()

    assert response.status_code == 200
    body = response.json()
    assert body[0]["id"] == job.id
    assert body[0]["document_version_id"] == document.versions[0].id


def test_download_document_version_returns_original_file(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    document = seed_document(session_factory, "Manual")
    version = document.versions[0]
    version_path = tmp_path / "storage" / version.storage_key
    version_path.parent.mkdir(parents=True, exist_ok=True)
    version_path.write_bytes(b"docx bytes")
    try:
        response = client.get(f"/api/document-versions/{version.id}/download")
    finally:
        clear_overrides()

    assert response.status_code == 200
    assert response.content == b"docx bytes"
    assert "Manual.docx" in response.headers["content-disposition"]


def test_set_current_document_version_promotes_selected_version(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    document = seed_document(session_factory, "Manual")
    version_id = document.versions[0].id
    try:
        response = client.post(f"/api/document-versions/{version_id}/set-current")
        detail = client.get(f"/api/documents/{document.id}")
    finally:
        clear_overrides()

    assert response.status_code == 200
    body = response.json()
    assert body["version_number"] == 2
    assert body["original_filename"] == "Manual.docx"
    assert detail.json()["latest_version"]["id"] == body["id"]


def test_one_click_document_workflow_uploads_and_enqueues_parse(tmp_path: Path) -> None:
    client, _, enqueued = make_api_client(tmp_path)
    try:
        response = client.post(
            "/api/documents/one-click",
            files={
                "file": (
                    "Manual.docx",
                    b"PK\x03\x04docx",
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
        )
    finally:
        clear_overrides()

    assert response.status_code == 202
    body = response.json()
    assert body["document"]["title"] == "Manual"
    assert body["parse_job"]["status"] == "uploaded"
    assert body["indexing_record"] is None
    assert enqueued == [body["parse_job"]["id"]]
