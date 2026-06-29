from pathlib import Path

import pytest
from docflow_worker.parsers import (
    ParserRegistry,
    ParserRegistryError,
    ProfileRegistry,
    ProfileRegistryError,
    default_parser_registry,
)
from document_parser import (
    ExtractedDocument,
    ExtractionCapability,
    ParseOptions,
    ParserCapability,
    ProfileCapability,
)


class FakeParser:
    parser_id = "fake"
    supported_extensions = frozenset({".fake"})

    def supports(self, source_path: Path) -> bool:
        return source_path.suffix.lower() in self.supported_extensions


class AlternateFakeParser(FakeParser):
    parser_id = "alternate-fake"


class FakeProcessor:
    capability = ProfileCapability(
        profile="generic",
        supported_document_types=frozenset({"generic"}),
        required_extraction_capabilities=frozenset({ExtractionCapability.PARAGRAPHS}),
        optional_extraction_capabilities=frozenset({ExtractionCapability.HEADINGS}),
        output_semantics=frozenset({"preserved_reading_order"}),
        compatible_formats=frozenset({"fake"}),
        is_fallback=True,
        processor_version="1",
    )

    def process(
        self, document: ExtractedDocument, options: ParseOptions
    ) -> ExtractedDocument:
        return document


def test_default_parser_registry_contains_supported_v04_parsers() -> None:
    registry = default_parser_registry()

    assert registry.registered_extensions() == (".docx", ".markdown", ".md", ".txt")
    assert registry.get_for_path(Path("manual.docx")).parser_id == "docx"
    assert registry.get_for_path(Path("notes.md")).parser_id == "markdown"
    assert registry.get_for_path(Path("notes.txt")).parser_id == "text"


def test_parser_registry_rejects_unknown_extension() -> None:
    registry = default_parser_registry()

    with pytest.raises(ParserRegistryError, match="unsupported document extension"):
        registry.get_for_path(Path("manual.pdf"))


def test_parser_registry_rejects_duplicate_extension() -> None:
    registry = ParserRegistry()
    registry.register(FakeParser())

    with pytest.raises(ParserRegistryError, match="already registered"):
        registry.register(FakeParser())


def test_parser_registry_allows_multiple_candidates_for_one_format() -> None:
    registry = ParserRegistry(version="test")
    registry.register(FakeParser())
    registry.register(AlternateFakeParser())

    assert [parser.parser_id for parser in registry.candidates_for_path(Path("input.fake"))] == [
        "fake",
        "alternate-fake",
    ]
    assert registry.get_for_path(Path("input.fake"), parser_id="alternate-fake").parser_id == (
        "alternate-fake"
    )


def test_profile_registry_matches_required_capabilities() -> None:
    profile_registry = ProfileRegistry(version="test")
    profile_registry.register(FakeProcessor())
    parser = ParserCapability(
        parser_id="fake",
        supported_formats=frozenset({"fake"}),
        extraction_capabilities=frozenset(
            {ExtractionCapability.PARAGRAPHS, ExtractionCapability.HEADINGS}
        ),
        supported_options=frozenset(),
        parser_version="1",
    )

    assert profile_registry.compatible_profiles(parser, "fake", "generic") == (
        FakeProcessor.capability,
    )


def test_profile_registry_rejects_capability_mismatch_and_duplicates() -> None:
    registry = ProfileRegistry()
    processor = FakeProcessor()
    registry.register(processor)
    parser = ParserCapability(
        parser_id="fake",
        supported_formats=frozenset({"fake"}),
        extraction_capabilities=frozenset({ExtractionCapability.HEADINGS}),
        supported_options=frozenset(),
        parser_version="1",
    )

    assert registry.compatible_profiles(parser, "fake") == ()
    with pytest.raises(ProfileRegistryError, match="already registered"):
        registry.register(processor)


def test_profile_capability_rejects_free_string_capability() -> None:
    with pytest.raises(ValueError, match="ExtractionCapability"):
        ProfileCapability(
            profile="generic",
            supported_document_types=frozenset({"generic"}),
            required_extraction_capabilities=frozenset({"paragraphs"}),  # type: ignore[arg-type]
            optional_extraction_capabilities=frozenset(),
            output_semantics=frozenset(),
            compatible_formats=frozenset({"fake"}),
            is_fallback=True,
            processor_version="1",
        )
