from pathlib import Path

from api_test_utils import (
    clear_overrides,
    make_api_client,
    seed_artifact,
    seed_document,
    seed_parse_job,
)
from docflow_shared import ArtifactKind, JobStatus


def test_list_document_artifacts_returns_registered_artifacts(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    document = seed_document(session_factory)
    job = seed_parse_job(session_factory, document, JobStatus.PARSED)
    seed_artifact(session_factory, job, "parse_jobs/job/manual.md")
    try:
        response = client.get(f"/api/documents/{document.id}/artifacts")
    finally:
        clear_overrides()

    assert response.status_code == 200
    assert response.json()[0]["filename"] == "manual.md"


def test_download_artifact_returns_registered_file(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    storage_root = tmp_path / "storage"
    artifact_path = storage_root / "parse_jobs" / "job" / "manual.md"
    artifact_path.parent.mkdir(parents=True)
    artifact_path.write_text("# Manual", encoding="utf-8")
    document = seed_document(session_factory)
    job = seed_parse_job(session_factory, document, JobStatus.PARSED)
    artifact = seed_artifact(
        session_factory,
        job,
        "parse_jobs/job/manual.md",
        artifact_kind=ArtifactKind.MARKDOWN,
    )
    try:
        response = client.get(f"/api/artifacts/{artifact.id}/download")
    finally:
        clear_overrides()

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/markdown")
    assert response.text == "# Manual"


def test_download_artifact_returns_404_for_missing_file(tmp_path: Path) -> None:
    client, session_factory, _ = make_api_client(tmp_path)
    document = seed_document(session_factory)
    job = seed_parse_job(session_factory, document, JobStatus.PARSED)
    artifact = seed_artifact(session_factory, job, "parse_jobs/job/missing.md")
    try:
        response = client.get(f"/api/artifacts/{artifact.id}/download")
    finally:
        clear_overrides()

    assert response.status_code == 404
    assert response.json()["detail"]["error"]["code"] == "artifact_file_not_found"
