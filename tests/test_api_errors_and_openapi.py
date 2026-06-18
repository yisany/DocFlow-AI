from pathlib import Path

from api_test_utils import clear_overrides, make_api_client


def test_openapi_contains_document_management_routes(tmp_path: Path) -> None:
    client, _, _ = make_api_client(tmp_path)
    try:
        response = client.get("/openapi.json")
    finally:
        clear_overrides()

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/api/documents" in paths
    assert "/api/documents/{document_id}" in paths
    assert "/api/documents/{document_id}/parse" in paths
    assert "/api/parse-jobs/{parse_job_id}" in paths
    assert "/api/artifacts/{artifact_id}/download" in paths
    assert "/api/conversations" in paths
    assert "/api/conversations/{conversation_id}" in paths
    assert "/api/conversations/{conversation_id}/messages" in paths
    assert "/api/conversations/{conversation_id}/chat/stream" in paths


def test_error_response_uses_stable_envelope(tmp_path: Path) -> None:
    client, _, _ = make_api_client(tmp_path)
    try:
        response = client.get("/api/documents/missing")
    finally:
        clear_overrides()

    assert response.status_code == 404
    assert response.json() == {
        "detail": {
            "error": {
                "code": "document_not_found",
                "message": "document not found",
            }
        }
    }
