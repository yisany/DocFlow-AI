from pathlib import Path

import pytest
from docflow_worker.parsers import (
    DeterministicParserRouter,
    default_extractor_registry,
    default_parser_registry,
)
from document_parser import (
    BlockType,
    ParseOptions,
    ParserSelection,
    ParserSelectionSource,
    RoutingRequest,
)
from markdown_parser import MarkdownEncodingError, MarkdownParser, MarkdownProbeLimits
from text_parser import TextEncodingError, TextParser, TextProbeLimits


def test_markdown_probe_and_extractor_preserve_lightweight_structure(tmp_path: Path) -> None:
    source = tmp_path / "guide.md"
    source.write_text(
        "# Guide\n\n- first step\n\n| Name | Value |\n\n![local](assets/a.png)\n",
        encoding="utf-8",
    )
    parser = MarkdownParser()

    probe = parser.probe(source, MarkdownProbeLimits(max_lines=3, max_sampled_chars=20))
    document = parser.extract(source)

    assert probe.content_features["title"] == "Guide"
    assert len(probe.sampled_text) <= 20
    assert [block.type for block in document.blocks] == [
        BlockType.HEADING,
        BlockType.LIST,
        BlockType.TABLE,
        BlockType.IMAGE,
    ]
    assert document.blocks[-1].resource_ref == document.media[0].resource_id
    assert document.warnings == ()


def test_markdown_marks_remote_and_parent_resources_without_loading_them(tmp_path: Path) -> None:
    source = tmp_path / "unsafe.md"
    source.write_text(
        "![remote](https://example.test/a.png)\n![parent](../secret.png)\n",
        encoding="utf-8",
    )

    document = MarkdownParser().extract(source)

    assert len(document.warnings) == 2
    assert all("not loaded" in warning for warning in document.warnings)
    assert [item.content for item in document.media] == [None, None]


def test_markdown_parse_writes_standard_artifacts(tmp_path: Path) -> None:
    source = tmp_path / "notes.markdown"
    source.write_text("Meeting notes\n", encoding="utf-8-sig")

    result = MarkdownParser().parse(
        source, tmp_path / "output", ParseOptions(parser_id="generic", create_zip=True)
    )

    assert result.extractor_id == "markdown"
    assert result.primary_markdown.read_text(encoding="utf-8").startswith("# notes")
    assert {path.name for path in result.artifacts} == {
        "notes.md",
        "extracted.json",
        "output.zip",
    }


def test_markdown_rejects_non_utf8_with_shared_user_action(tmp_path: Path) -> None:
    source = tmp_path / "invalid.md"
    source.write_bytes(b"\x80\x81")

    with pytest.raises(MarkdownEncodingError) as exc_info:
        MarkdownParser().probe(source)

    assert exc_info.value.pipeline_error.user_action.value == "check_file_encoding"


@pytest.mark.parametrize(
    ("encoding", "prefix"),
    [("utf-8", b""), ("utf-16-le", b"\xff\xfe"), ("utf-16-be", b"\xfe\xff")],
)
def test_text_parser_supports_controlled_encodings(
    tmp_path: Path, encoding: str, prefix: bytes
) -> None:
    source = tmp_path / f"{encoding}.txt"
    source.write_bytes(prefix + "First paragraph\n\nSecond paragraph".encode(encoding))
    parser = TextParser()

    probe = parser.probe(source, TextProbeLimits(max_sampled_bytes=100))
    document = parser.extract(source)

    assert probe.content_features["encoding"] in {"utf-8-sig", "utf-16-le", "utf-16-be"}
    assert [block.text for block in document.blocks] == [
        "First paragraph",
        "Second paragraph",
    ]
    assert document.blocks[0].source_span is not None
    assert document.blocks[0].source_span.start == 0


def test_text_parser_rejects_invalid_and_suspicious_encoding(tmp_path: Path) -> None:
    invalid = tmp_path / "invalid.txt"
    invalid.write_bytes(b"\x80\x81\x82")
    suspicious = tmp_path / "suspicious.txt"
    suspicious.write_bytes(b"A\x00B")

    for source in (invalid, suspicious):
        with pytest.raises(TextEncodingError) as exc_info:
            TextParser().extract(source)
        assert exc_info.value.pipeline_error.user_action.value == "check_file_encoding"


def test_text_probe_is_bounded_and_empty_text_is_valid(tmp_path: Path) -> None:
    source = tmp_path / "empty.txt"
    source.write_bytes(b"")

    probe = TextParser().probe(source, TextProbeLimits(max_sampled_chars=1))
    document = TextParser().extract(source)

    assert probe.sampled_text == ""
    assert document.blocks == ()


def test_text_parse_writes_generic_markdown_and_manifest(tmp_path: Path) -> None:
    source = tmp_path / "notes.txt"
    source.write_text("First\n\nSecond", encoding="utf-8")

    result = TextParser().parse(
        source, tmp_path / "output", ParseOptions(parser_id="generic", create_zip=False)
    )

    assert result.extractor_id == "text"
    assert result.primary_markdown.read_text(encoding="utf-8") == "# notes\n\nFirst\n\nSecond\n"
    assert {path.name for path in result.artifacts} == {"notes.md", "extracted.json"}


def test_lightweight_formats_route_through_generic_without_rewriting_classification(
    tmp_path: Path,
) -> None:
    router = DeterministicParserRouter(
        default_extractor_registry(), default_parser_registry()
    )

    for doc_type, extractor_id in (("md", "markdown"), ("txt", "text")):
        result = router.route(
            RoutingRequest(
                doc_type=doc_type,
                extractor_id=extractor_id,
                automatic_selection=ParserSelection(
                    parser_id="generic",
                    confidence=1.0,
                    source=ParserSelectionSource.FALLBACK,
                    classifier_version="test",
                ),
            )
        )
        assert result.routing_decision.parser_id == "generic"
        assert result.routing_decision.source is ParserSelectionSource.FALLBACK
