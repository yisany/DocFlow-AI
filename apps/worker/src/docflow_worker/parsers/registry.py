from pathlib import Path

from document_parser import DocumentParser, ExtractorCapability, ParserCapability, ParserProcessor
from docx_parser import DocxParser, parser_processors
from markdown_parser import MarkdownParser
from text_parser import TextParser


class ExtractorRegistryError(ValueError):
    pass


class ParserRegistryError(ValueError):
    pass


class ExtractorRegistry:
    def __init__(self, *, version: str = "2") -> None:
        self.version = version
        self._extractors: dict[str, DocumentParser] = {}
        self._capabilities: dict[str, ExtractorCapability] = {}
        self._ids_by_extension: dict[str, str] = {}
        self._ids_by_doc_type: dict[str, str] = {}

    def register(self, extractor: DocumentParser) -> None:
        capability = extractor.capability
        if extractor.extractor_id != capability.extractor_id:
            raise ExtractorRegistryError("extractor_id does not match capability")
        if extractor.extractor_id in self._extractors:
            raise ExtractorRegistryError(f"extractor already registered: {extractor.extractor_id}")
        self._extractors[extractor.extractor_id] = extractor
        self._capabilities[extractor.extractor_id] = capability
        for doc_type in capability.supported_doc_types:
            self._ids_by_doc_type[doc_type] = extractor.extractor_id
        for extension in extractor.supported_extensions:
            self._ids_by_extension[normalize_extension(extension)] = extractor.extractor_id

    def get_for_path(self, source_path: Path) -> DocumentParser:
        extractor_id = self._ids_by_extension.get(normalize_extension(source_path.suffix))
        if extractor_id is None:
            raise ExtractorRegistryError(
                f"unsupported document extension: {source_path.suffix.lower() or '<none>'}"
            )
        return self._extractors[extractor_id]

    def get(self, extractor_id: str) -> DocumentParser:
        try:
            return self._extractors[extractor_id]
        except KeyError as exc:
            raise ExtractorRegistryError(f"unknown extractor_id: {extractor_id}") from exc

    def get_capability(self, extractor_id: str) -> ExtractorCapability:
        try:
            return self._capabilities[extractor_id]
        except KeyError as exc:
            raise ExtractorRegistryError(f"unknown extractor_id: {extractor_id}") from exc

    def doc_type_for_path(self, source_path: Path) -> str:
        return next(iter(self.get_for_path(source_path).capability.supported_doc_types))

    def registered_extensions(self) -> tuple[str, ...]:
        return tuple(sorted(self._ids_by_extension))


class ParserRegistry:
    def __init__(self, *, version: str = "2") -> None:
        self.version = version
        self._processors: dict[str, ParserProcessor] = {}

    def register(self, processor: ParserProcessor) -> None:
        parser_id = processor.capability.parser_id
        if parser_id in self._processors:
            raise ParserRegistryError(f"parser already registered: {parser_id}")
        self._processors[parser_id] = processor

    def get(self, parser_id: str) -> ParserProcessor:
        try:
            return self._processors[parser_id]
        except KeyError as exc:
            raise ParserRegistryError(f"unknown parser_id: {parser_id}") from exc

    def get_capability(self, parser_id: str) -> ParserCapability:
        return self.get(parser_id).capability

    def compatible_parsers(
        self, extractor: ExtractorCapability, doc_type: str
    ) -> tuple[ParserCapability, ...]:
        return tuple(
            processor.capability
            for processor in self._processors.values()
            if processor.capability.is_compatible_with(extractor, doc_type)
        )


def default_extractor_registry() -> ExtractorRegistry:
    registry = ExtractorRegistry()
    registry.register(DocxParser())
    registry.register(MarkdownParser())
    registry.register(TextParser())
    return registry


def default_parser_registry() -> ParserRegistry:
    registry = ParserRegistry()
    for processor in parser_processors():
        registry.register(processor)
    return registry


def normalize_extension(extension: str) -> str:
    extension = extension.strip().lower()
    if not extension:
        return ""
    return extension if extension.startswith(".") else f".{extension}"
