from pathlib import Path

from api_test_utils import clear_overrides, make_api_client, seed_document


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
