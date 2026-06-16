from pathlib import Path

import pytest
from docflow_worker.parsers import ParserRegistry, ParserRegistryError, default_parser_registry


class FakeParser:
    parser_id = "fake"
    supported_extensions = frozenset({".fake"})

    def supports(self, source_path: Path) -> bool:
        return source_path.suffix.lower() in self.supported_extensions


def test_default_parser_registry_contains_only_docx_parser() -> None:
    registry = default_parser_registry()

    assert registry.registered_extensions() == (".docx",)
    assert registry.get_for_path(Path("manual.docx")).parser_id == "docx"


def test_parser_registry_rejects_unknown_extension() -> None:
    registry = default_parser_registry()

    with pytest.raises(ParserRegistryError, match="unsupported document extension"):
        registry.get_for_path(Path("manual.pdf"))


def test_parser_registry_rejects_duplicate_extension() -> None:
    registry = ParserRegistry()
    registry.register(FakeParser())

    with pytest.raises(ParserRegistryError, match="already registered"):
        registry.register(FakeParser())
