from pathlib import Path

from api_test_utils import clear_overrides, make_api_client
from docflow_api.config import Settings
from docflow_api.db import Document, ParseArtifact, ParseJob
from docflow_shared import DocumentStatus, JobStatus
from docflow_worker.parsers import ExtractorRegistry
from docflow_worker.tasks.parse import process_parse_job
from document_parser import ExtractorCapability, ParseOptions, ParseResult

DOCX_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


class StubDocxParser:
    extractor_id = "stub-docx"
    supported_extensions = frozenset({".docx"})
    capability = ExtractorCapability(
        extractor_id="stub-docx",
        supported_doc_types=frozenset({"docx"}),
        extraction_capabilities=frozenset(),
        supported_options=frozenset(),
        extractor_version="test",
    )

    def supports(self, source_path: Path) -> bool:
        return source_path.suffix.lower() == ".docx"

    def parse(self, source_path: Path, output_dir: Path, options: ParseOptions) -> ParseResult:
        output_dir.mkdir(parents=True, exist_ok=True)
        markdown = output_dir / "manual.md"
        metadata = output_dir / "manual.json"
        archive = output_dir / "manual.zip"
        markdown.write_text(f"# {options.title}\n\nsource={source_path.name}", encoding="utf-8")
        metadata.write_text('{"status":"ok"}', encoding="utf-8")
        archive.write_bytes(b"zip")
        return ParseResult(
            extractor_id=self.extractor_id,
            source_path=source_path,
            output_dir=output_dir,
            primary_markdown=markdown,
            artifacts=(metadata, archive),
        )


def test_backend_upload_parse_artifact_download_workflow(tmp_path: Path) -> None:
    client, session_factory, enqueued = make_api_client(tmp_path)
    settings = Settings(storage_root=tmp_path / "storage", max_upload_bytes=1024, _env_file=None)
    registry = ExtractorRegistry()
    registry.register(StubDocxParser())

    try:
        upload_response = client.post(
            "/api/documents",
            files={"file": ("manual.docx", b"docx", DOCX_CONTENT_TYPE)},
        )
        assert upload_response.status_code == 201
        document_id = upload_response.json()["id"]

        parse_response = client.post(f"/api/documents/{document_id}/parse")
        assert parse_response.status_code == 202
        parse_job_id = parse_response.json()["id"]
        assert enqueued == [parse_job_id]

        processed_job = process_parse_job(
            parse_job_id,
            session_factory=session_factory,
            settings=settings,
            registry=registry,
        )
        assert processed_job.status == JobStatus.DONE

        job_response = client.get(f"/api/parse-jobs/{parse_job_id}")
        assert job_response.status_code == 200
        assert job_response.json()["status"] == "done"
        assert job_response.json()["progress_percent"] == 100

        artifacts_response = client.get(f"/api/documents/{document_id}/artifacts")
        assert artifacts_response.status_code == 200
        artifacts = artifacts_response.json()
        assert {artifact["artifact_kind"] for artifact in artifacts} == {
            "markdown",
            "json",
            "zip",
        }

        markdown_artifact = next(
            artifact for artifact in artifacts if artifact["artifact_kind"] == "markdown"
        )
        download_response = client.get(f"/api/artifacts/{markdown_artifact['id']}/download")
        assert download_response.status_code == 200
        assert download_response.headers["content-type"].startswith("text/markdown")
        assert download_response.text.startswith("# manual")

        detail_response = client.get(f"/api/documents/{document_id}")
        assert detail_response.status_code == 200
        assert detail_response.json()["status"] == "parsed"

        with session_factory() as session:
            assert session.query(Document).count() == 1
            assert session.query(ParseJob).count() == 1
            assert session.query(ParseArtifact).count() == 3
    finally:
        clear_overrides()


def test_backend_parse_failure_is_queryable_and_retryable(tmp_path: Path) -> None:
    client, session_factory, enqueued = make_api_client(tmp_path)
    settings = Settings(storage_root=tmp_path / "storage", max_upload_bytes=1024, _env_file=None)
    empty_registry = ExtractorRegistry()

    try:
        upload_response = client.post(
            "/api/documents",
            files={"file": ("manual.docx", b"docx", DOCX_CONTENT_TYPE)},
        )
        document_id = upload_response.json()["id"]
        parse_job_id = client.post(f"/api/documents/{document_id}/parse").json()["id"]

        failed_job = process_parse_job(
            parse_job_id,
            session_factory=session_factory,
            settings=settings,
            registry=empty_registry,
        )
        assert failed_job.status == JobStatus.FAIL
        assert str(settings.storage_root) not in (failed_job.error_message or "")

        job_response = client.get(f"/api/parse-jobs/{parse_job_id}")
        assert job_response.status_code == 200
        assert job_response.json()["status"] == "fail"
        assert job_response.json()["error_message"].startswith("ExtractorRegistryError")

        retry_response = client.post(f"/api/parse-jobs/{parse_job_id}/retry")
        assert retry_response.status_code == 200
        assert retry_response.json()["status"] == "uploaded"
        assert enqueued == [parse_job_id, retry_response.json()["id"]]

        with session_factory() as session:
            document = session.get(Document, document_id)
            assert document is not None
            assert document.status == DocumentStatus.UPLOADED
            assert session.query(ParseJob).count() == 2
    finally:
        clear_overrides()
