from pathlib import Path

import pytest
from docflow_worker.parsers import (
    ExtractorRegistryError,
    ParserRegistryError,
    default_extractor_registry,
    default_parser_registry,
)


def test_default_extractor_registry_maps_supported_formats() -> None:
    registry = default_extractor_registry()
    assert registry.registered_extensions() == (".docx", ".markdown", ".md", ".txt")
    assert registry.get_for_path(Path("manual.docx")).extractor_id == "docx"
    assert registry.doc_type_for_path(Path("notes.md")) == "md"
    assert registry.doc_type_for_path(Path("notes.txt")) == "txt"


def test_extractor_registry_rejects_unknown_extension() -> None:
    with pytest.raises(ExtractorRegistryError, match="unsupported document extension"):
        default_extractor_registry().get_for_path(Path("manual.pdf"))


def test_parser_registry_exposes_capability_matrix() -> None:
    extractors = default_extractor_registry()
    parsers = default_parser_registry()
    docx = extractors.get_capability("docx")
    text = extractors.get_capability("text")
    assert {item.parser_id for item in parsers.compatible_parsers(docx, "docx")} == {
        "generic",
        "job-guide",
    }
    assert {item.parser_id for item in parsers.compatible_parsers(text, "txt")} == {"generic"}
    with pytest.raises(ParserRegistryError, match="unknown parser_id"):
        parsers.get("unknown")
