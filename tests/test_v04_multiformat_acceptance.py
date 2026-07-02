from io import BytesIO
from pathlib import Path

import pytest
from api_test_utils import clear_overrides, make_api_client
from docflow_api.config import Settings
from docflow_shared import JobStatus
from docflow_worker.tasks.parse import process_parse_job
from docx import Document as DocxDocument


@pytest.mark.parametrize(
    ("filename", "content_type", "content", "extractor_id", "parser_id"),
    [
        (
            "guide.docx",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "docx",
            "docx",
            "job-guide",
        ),
        (
            "notes.md",
            "text/markdown",
            b"# Interface notes\n\nA generic architecture document.\n",
            "markdown",
            "generic",
        ),
        (
            "notes.txt",
            "text/plain",
            "通用说明\n\n用于验证文本解析闭环。".encode(),
            "text",
            "generic",
        ),
    ],
)
def test_upload_route_parse_quality_and_download_for_supported_formats(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    filename: str,
    content_type: str,
    content: bytes | str,
    extractor_id: str,
    parser_id: str,
) -> None:
    monkeypatch.setenv("LLM_ENABLE", "False")
    client, session_factory, enqueued = make_api_client(
        tmp_path,
        max_upload_bytes=1024 * 1024,
    )
    settings = Settings(storage_root=tmp_path / "storage", _env_file=None)
    payload = job_guide_docx() if content == "docx" else content

    try:
        upload = client.post(
            "/api/documents",
            files={"file": (filename, payload, content_type)},
        )
        assert upload.status_code == 201, upload.text
        document_id = upload.json()["id"]
        created = client.post(f"/api/documents/{document_id}/parse")
        assert created.status_code == 202
        job_id = created.json()["id"]
        assert enqueued == [job_id]

        job = process_parse_job(
            job_id,
            session_factory=session_factory,
            settings=settings,
        )

        assert job.status == JobStatus.DONE
        response = client.get(f"/api/parse-jobs/{job_id}")
        assert response.status_code == 200
        body = response.json()
        assert body["routing_snapshot"]["schema_version"] == "2"
        assert body["routing_snapshot"]["extractor"]["extractor_id"] == extractor_id
        assert body["routing_snapshot"]["parser"]["parser_id"] == parser_id
        assert body["quality_report"]["quality_level"] in {"ok", "warning", "degraded"}
        assert body["pipeline_error"] is None

        artifacts = client.get(f"/api/documents/{document_id}/artifacts").json()
        assert any(item["filename"] == "parse_quality.json" for item in artifacts)
        markdown = next(item for item in artifacts if item["artifact_kind"] == "markdown")
        download = client.get(f"/api/artifacts/{markdown['id']}/download")
        assert download.status_code == 200
        assert download.text.strip()
    finally:
        clear_overrides()


def job_guide_docx() -> bytes:
    document = DocxDocument()
    document.add_heading("设备安装作业指导书", level=1)
    document.add_heading("作业流程", level=2)
    document.add_paragraph("1. 准备工作")
    document.add_heading("作业要领及标准", level=2)
    document.add_paragraph("按验收标准完成安装。")
    document.add_heading("安全提示", level=2)
    document.add_paragraph("作业前检查工具。")
    buffer = BytesIO()
    document.save(buffer)
    return buffer.getvalue()
