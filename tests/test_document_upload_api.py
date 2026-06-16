from pathlib import Path

from api_test_utils import clear_overrides, make_api_client
from docflow_api.db import Document

DOCX_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def test_upload_document_creates_document_and_version(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    try:
        response = client.post(
            "/api/documents",
            files={"file": ("manual.docx", b"docx", DOCX_CONTENT_TYPE)},
        )
    finally:
        clear_overrides()

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "manual"
    assert body["status"] == "uploaded"
    assert body["latest_version"]["original_filename"] == "manual.docx"

    with session_factory() as session:
        assert session.query(Document).count() == 1
        assert len(body["id"]) > 0


def test_upload_document_rejects_non_docx(tmp_path: Path) -> None:
    client, _, _ = make_api_client(tmp_path)
    try:
        response = client.post(
            "/api/documents",
            files={"file": ("manual.pdf", b"pdf", "application/pdf")},
        )
    finally:
        clear_overrides()

    assert response.status_code == 400
    assert response.json()["detail"]["error"]["code"] == "invalid_upload"


def test_upload_document_rejects_oversized_file(tmp_path: Path) -> None:
    client, _, _ = make_api_client(tmp_path)
    try:
        response = client.post(
            "/api/documents",
            files={"file": ("manual.docx", b"x" * 1025, DOCX_CONTENT_TYPE)},
        )
    finally:
        clear_overrides()

    assert response.status_code == 400
    assert response.json()["detail"]["error"]["message"] == "file exceeds maximum upload size"
