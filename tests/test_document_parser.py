from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from document_parser import DocumentParser, ParseOptions
from docx import Document
from docx_parser import DocxParser


def test_docx_parser_supports_extension_case_insensitively() -> None:
    parser = DocxParser()

    assert parser.supports(Path("guide.DOCX"))
    assert not parser.supports(Path("guide.pdf"))


def test_docx_parser_parse_maps_pipeline_outputs_to_protocol(tmp_path: Path) -> None:
    source = tmp_path / "550e8400-e29b-41d4-a716-446655440000_MDU-006_螺旋风管安装.docx"
    source.write_bytes(b"docx")
    output_dir = tmp_path / "parsed"
    zip_path = output_dir.with_suffix(".zip")

    def fake_convert_document(**kwargs: object) -> SimpleNamespace:
        output = Path(kwargs["output_dir"])
        assets_dir = output / "assets"
        assets_dir.mkdir(parents=True)
        paths = {
            "markdown_path": output / "MDU-006_螺旋风管安装.md",
            "kb_markdown_path": output / "MDU-006_螺旋风管安装.kb.md",
            "ragflow_markdown_path": output / "MDU-006_螺旋风管安装.ragflow.md",
            "images_json_path": output / "images.json",
            "chunks_json_path": output / "chunks.json",
        }
        for path in paths.values():
            path.write_text("{}" if path.suffix == ".json" else "# Guide\n", encoding="utf-8")
        (assets_dir / "figure-01.png").write_bytes(b"png")
        zip_path.write_bytes(b"zip")
        return SimpleNamespace(
            **paths,
            assets_dir=assets_dir,
            zip_path=zip_path,
        )

    parser: DocumentParser = DocxParser()
    options = ParseOptions(
        title="MDU-006_螺旋风管安装",
        render_pages=False,
        use_llm=False,
        parser_id="job-guide",
        create_zip=True,
        keep_intermediate=True,
        dpi=144,
    )
    with patch(
        "docx_parser.parser.convert_document",
        side_effect=fake_convert_document,
    ) as convert_mock:
        result = parser.parse(source, output_dir, options)

    assert result.extractor_id == "docx"
    assert result.source_path == source.resolve()
    assert result.output_dir == output_dir.resolve()
    assert result.primary_markdown == output_dir.resolve() / "MDU-006_螺旋风管安装.md"
    assert zip_path.resolve() in result.artifacts
    assert output_dir.resolve() / "MDU-006_螺旋风管安装.kb.md" in result.artifacts
    assert output_dir.resolve() / "MDU-006_螺旋风管安装.ragflow.md" in result.artifacts
    assert output_dir.resolve() / "images.json" in result.artifacts
    assert output_dir.resolve() / "chunks.json" in result.artifacts
    assert result.metadata["llm_enabled"] is False
    assert result.metadata["zip_created"] is True
    convert_mock.assert_called_once_with(
        input_file=source.resolve(),
        output_dir=output_dir.resolve(),
        title="MDU-006_螺旋风管安装",
        output_stem="MDU-006_螺旋风管安装",
        render_page_images=False,
        create_zip=True,
        keep_temp=False,
        keep_intermediate=True,
        llm_rewrite=False,
        no_llm=True,
        profile="job-guide",
        dpi=144,
    )


def test_docx_parser_parse_rejects_non_docx_input(tmp_path: Path) -> None:
    source = tmp_path / "guide.pdf"
    source.write_bytes(b"pdf")

    with pytest.raises(ValueError, match="Unsupported document type"):
        DocxParser().parse(source, tmp_path / "output", ParseOptions())


def test_docx_parser_parse_rejects_non_positive_dpi(tmp_path: Path) -> None:
    source = tmp_path / "guide.docx"
    source.write_bytes(b"docx")

    with pytest.raises(ValueError, match="dpi"):
        DocxParser().parse(source, tmp_path / "output", ParseOptions(dpi=0))


def test_docx_parser_parse_generates_offline_artifacts(tmp_path: Path) -> None:
    source = tmp_path / "guide.docx"
    document = Document()
    document.add_heading("作业指导书", level=1)
    document.add_paragraph("准备工作")
    document.add_paragraph("检查工具并确认 500mm 安装间距。")
    document.save(source)

    with patch("docx_parser.pipeline.convert.extract_with_pandoc", return_value=False):
        result = DocxParser().parse(
            source,
            tmp_path / "output",
            ParseOptions(render_pages=False, use_llm=False, create_zip=True),
        )

    artifact_names = {path.name for path in result.artifacts}
    assert {
        "guide.md",
        "guide.kb.md",
        "guide.ragflow.md",
        "images.json",
        "chunks.json",
        "output.zip",
    } <= artifact_names
    assert result.primary_markdown.read_text(encoding="utf-8").startswith("# guide")
