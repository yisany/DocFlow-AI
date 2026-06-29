from pathlib import Path
from unittest.mock import patch

import pytest
from document_parser import (
    BlockType,
    ExtractedBlock,
    ExtractedDocument,
    ExtractionCapability,
    ParseOptions,
)
from docx import Document
from docx_parser import (
    DocxParser,
    DocxProbeLimits,
    GenericProfileProcessor,
    JobGuideProcessor,
    extract_docx,
    probe_docx,
    profile_processors,
)
from PIL import Image


def test_docx_probe_samples_within_limits_without_creating_artifacts(tmp_path: Path) -> None:
    source = tmp_path / "sample.docx"
    document = Document()
    document.core_properties.title = "Sample"
    document.add_heading("Heading one", level=1)
    document.add_heading("Heading two", level=2)
    for index in range(5):
        document.add_paragraph(f"Paragraph {index}")
    table = document.add_table(rows=2, cols=3)
    for index, cell in enumerate(table.rows[0].cells):
        cell.text = f"Header {index}"
    document.save(source)

    before = {path.name for path in tmp_path.iterdir()}
    result = probe_docx(
        source,
        DocxProbeLimits(
            max_headings=1,
            max_paragraphs=2,
            max_tables=1,
            max_table_columns=2,
            max_sampled_chars=30,
        ),
    )

    assert result.format == "docx"
    assert result.content_features["heading_samples"] == ["Heading one"]
    assert result.content_features["table_headers"] == [["Header 0", "Header 1"]]
    assert len(result.sampled_text) <= 30
    assert {path.name for path in tmp_path.iterdir()} == before


def test_docx_probe_handles_empty_and_rejects_invalid_inputs(tmp_path: Path) -> None:
    empty_source = tmp_path / "empty.docx"
    Document().save(empty_source)

    result = probe_docx(empty_source)

    assert result.sampled_text == ""
    assert result.content_features["table_count"] == 0

    damaged = tmp_path / "damaged.docx"
    damaged.write_bytes(b"not a package")
    with pytest.raises(ValueError, match="invalid DOCX"):
        probe_docx(damaged)
    with pytest.raises(ValueError, match="size limit"):
        probe_docx(empty_source, DocxProbeLimits(max_file_bytes=1))


def test_docx_extractor_preserves_paragraph_table_and_image_order(tmp_path: Path) -> None:
    source = tmp_path / "ordered.docx"
    image_path = tmp_path / "sample.png"
    Image.new("RGB", (2, 2), color="white").save(image_path)
    document = Document()
    document.add_heading("Title", level=1)
    document.add_paragraph("Introduction")
    table = document.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "A"
    table.rows[0].cells[1].text = "B"
    document.add_picture(str(image_path))
    document.save(source)

    extracted = extract_docx(source)

    assert [block.type for block in extracted.blocks] == [
        BlockType.HEADING,
        BlockType.PARAGRAPH,
        BlockType.TABLE,
        BlockType.IMAGE,
    ]
    assert extracted.blocks[2].resource_ref == extracted.tables[0].resource_id
    assert extracted.blocks[3].resource_ref == extracted.media[0].resource_id
    assert extracted.media[0].content is not None
    assert [block.order_index for block in extracted.blocks] == [0, 1, 2, 3]


def test_generic_processor_preserves_content_without_business_sections(tmp_path: Path) -> None:
    source = tmp_path / "notes.docx"
    document = Document()
    document.add_heading("Meeting notes", level=1)
    document.add_paragraph("Discuss the delivery date.")
    document.save(source)
    extracted = extract_docx(source)
    processor = GenericProfileProcessor()

    processed = processor.process(extracted, ParseOptions(profile="generic"))
    markdown = processor.render_markdown(
        processor.build_structure("# Meeting notes\n\nDiscuss the delivery date.", "Meeting notes")
    )

    assert processed.blocks == extracted.blocks
    assert processed.source_metadata["profile"] == "generic"
    assert "Discuss the delivery date." in markdown
    assert "作业流程" not in markdown
    assert "未从原文中识别" not in markdown


def test_generic_processor_warns_when_optional_parser_capabilities_are_unavailable() -> None:
    document = ExtractedDocument(
        blocks=(ExtractedBlock("paragraph-0", BlockType.PARAGRAPH, 0, text="Content"),),
        source_metadata={
            "extraction_capabilities": [ExtractionCapability.PARAGRAPHS.value]
        },
    )

    processed = GenericProfileProcessor().process(document, ParseOptions(profile="generic"))

    assert processed.blocks == document.blocks
    assert processed.warnings[0].startswith("optional extraction capabilities unavailable:")


def test_job_guide_processor_assigns_sections_without_reordering(tmp_path: Path) -> None:
    source = tmp_path / "guide.docx"
    document = Document()
    document.add_heading("作业流程", level=1)
    document.add_paragraph("准备工作")
    document.add_heading("安全提示", level=1)
    document.add_paragraph("佩戴防护装备")
    document.save(source)
    extracted = extract_docx(source)
    processor = JobGuideProcessor()

    processed = processor.process(extracted, ParseOptions(profile="job-guide"))
    structure = processor.build_structure("准备工作\n安全提示\n佩戴防护装备", "Guide")
    markdown = processor.render_markdown(structure)

    assert [block.block_id for block in processed.blocks] == [
        block.block_id for block in extracted.blocks
    ]
    assert processed.blocks[-1].metadata["job_guide_section"] == "4. 安全提示"
    assert "## 1. 作业流程" in markdown
    assert "## 4. 安全提示" in markdown


def test_profile_catalog_contains_generic_and_job_guide() -> None:
    processors = profile_processors()

    assert [processor.capability.profile for processor in processors] == [
        "generic",
        "job-guide",
    ]
    assert processors[0].capability.is_fallback is True
    assert processors[1].capability.is_fallback is False


def test_docx_parser_generic_profile_does_not_use_job_guide_llm(tmp_path: Path) -> None:
    source = tmp_path / "notes.docx"
    document = Document()
    document.add_heading("Meeting notes", level=1)
    document.add_paragraph("Discuss the delivery date.")
    document.save(source)

    with (
        patch("docx_parser.pipeline.convert.extract_with_pandoc", return_value=False),
        patch("docx_parser.pipeline.convert.rewrite_with_llm_pipeline") as rewrite_mock,
    ):
        result = DocxParser().parse(
            source,
            tmp_path / "output",
            ParseOptions(
                profile="generic",
                render_pages=False,
                use_llm=True,
                create_zip=False,
            ),
        )

    markdown = result.primary_markdown.read_text(encoding="utf-8")
    assert "Discuss the delivery date." in markdown
    assert "## 1. 作业流程" not in markdown
    assert result.metadata["profile"] == "generic"
    assert result.metadata["llm_enabled"] is False
    rewrite_mock.assert_not_called()
