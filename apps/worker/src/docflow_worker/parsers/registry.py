from pathlib import Path

from document_parser import DocumentParser
from docx_parser import DocxParser


class ParserRegistryError(ValueError):
    pass


class ParserRegistry:
    def __init__(self) -> None:
        self._parsers_by_extension: dict[str, DocumentParser] = {}

    def register(self, parser: DocumentParser) -> None:
        for extension in parser.supported_extensions:
            normalized = normalize_extension(extension)
            if normalized in self._parsers_by_extension:
                raise ParserRegistryError(f"parser already registered for {normalized}")
            self._parsers_by_extension[normalized] = parser

    def get_for_path(self, source_path: Path) -> DocumentParser:
        extension = normalize_extension(source_path.suffix)
        parser = self._parsers_by_extension.get(extension)
        if parser is None:
            raise ParserRegistryError(f"unsupported document extension: {extension or '<none>'}")
        return parser

    def registered_extensions(self) -> tuple[str, ...]:
        return tuple(sorted(self._parsers_by_extension))


def default_parser_registry() -> ParserRegistry:
    registry = ParserRegistry()
    registry.register(DocxParser())
    return registry


def normalize_extension(extension: str) -> str:
    extension = extension.strip().lower()
    if not extension:
        return ""
    return extension if extension.startswith(".") else f".{extension}"
