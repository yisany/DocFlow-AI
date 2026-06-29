from dataclasses import fields
from pathlib import Path

from document_parser import (
    DocumentParser,
    ParseOptions,
    ParserCapability,
    ProfileCapability,
    ProfileProcessor,
)
from docx_parser import DocxParser, profile_processors
from markdown_parser import MarkdownParser
from text_parser import TextParser


class ParserRegistryError(ValueError):
    pass


class ProfileRegistryError(ValueError):
    pass


class ParserRegistry:
    def __init__(self, *, version: str = "1") -> None:
        self.version = version
        self._parsers_by_id: dict[str, DocumentParser] = {}
        self._capabilities_by_id: dict[str, ParserCapability] = {}
        self._parser_ids_by_extension: dict[str, list[str]] = {}
        self._parser_ids_by_format: dict[str, list[str]] = {}

    def register(
        self,
        parser: DocumentParser,
        capability: ParserCapability | None = None,
    ) -> None:
        capability = capability or _infer_legacy_capability(parser)
        if parser.parser_id != capability.parser_id:
            raise ParserRegistryError("parser_id does not match capability")
        if parser.parser_id in self._parsers_by_id:
            raise ParserRegistryError(f"parser already registered: {parser.parser_id}")

        format_name = getattr(parser, "format", None)
        if format_name is None and len(capability.supported_formats) == 1:
            format_name = next(iter(capability.supported_formats))
        if format_name not in capability.supported_formats:
            raise ParserRegistryError("parser format does not match supported formats")

        self._parsers_by_id[parser.parser_id] = parser
        self._capabilities_by_id[parser.parser_id] = capability
        self._parser_ids_by_format.setdefault(format_name, []).append(parser.parser_id)
        for extension in parser.supported_extensions:
            normalized = normalize_extension(extension)
            self._parser_ids_by_extension.setdefault(normalized, []).append(parser.parser_id)

    def get_for_path(self, source_path: Path, parser_id: str | None = None) -> DocumentParser:
        candidates = self.candidates_for_path(source_path)
        if parser_id is not None:
            candidates = tuple(item for item in candidates if item.parser_id == parser_id)
        if not candidates:
            extension = normalize_extension(source_path.suffix)
            raise ParserRegistryError(f"unsupported document extension: {extension or '<none>'}")
        return candidates[0]

    def candidates_for_path(self, source_path: Path) -> tuple[DocumentParser, ...]:
        extension = normalize_extension(source_path.suffix)
        parser_ids = self._parser_ids_by_extension.get(extension, ())
        return tuple(self._parsers_by_id[parser_id] for parser_id in parser_ids)

    def capabilities_for_format(self, format: str) -> tuple[ParserCapability, ...]:
        parser_ids = self._parser_ids_by_format.get(format, ())
        if not parser_ids and format.startswith("."):
            parser_ids = self._parser_ids_by_extension.get(normalize_extension(format), ())
        return tuple(self._capabilities_by_id[parser_id] for parser_id in parser_ids)

    def get_capability(self, parser_id: str) -> ParserCapability:
        try:
            return self._capabilities_by_id[parser_id]
        except KeyError as exc:
            raise ParserRegistryError(f"unknown parser_id: {parser_id}") from exc

    def registered_extensions(self) -> tuple[str, ...]:
        return tuple(sorted(self._parser_ids_by_extension))


class ProfileRegistry:
    def __init__(self, *, version: str = "1") -> None:
        self.version = version
        self._processors: dict[str, ProfileProcessor] = {}

    def register(self, processor: ProfileProcessor) -> None:
        capability = processor.capability
        if capability.profile in self._processors:
            raise ProfileRegistryError(f"profile already registered: {capability.profile}")
        self._processors[capability.profile] = processor

    def get(self, profile: str) -> ProfileProcessor:
        try:
            return self._processors[profile]
        except KeyError as exc:
            raise ProfileRegistryError(f"unknown profile: {profile}") from exc

    def get_capability(self, profile: str) -> ProfileCapability:
        return self.get(profile).capability

    def compatible_profiles(
        self,
        parser: ParserCapability,
        format: str,
        document_type: str | None = None,
    ) -> tuple[ProfileCapability, ...]:
        capabilities = (processor.capability for processor in self._processors.values())
        return tuple(
            capability
            for capability in capabilities
            if capability.is_compatible_with(parser, format)
            and (
                document_type is None
                or document_type in capability.supported_document_types
                or capability.is_fallback
            )
        )


def default_parser_registry() -> ParserRegistry:
    registry = ParserRegistry()
    registry.register(DocxParser())
    registry.register(MarkdownParser())
    registry.register(TextParser())
    return registry


def default_profile_registry() -> ProfileRegistry:
    registry = ProfileRegistry()
    for processor in profile_processors():
        registry.register(processor)
    return registry


def normalize_extension(extension: str) -> str:
    extension = extension.strip().lower()
    if not extension:
        return ""
    return extension if extension.startswith(".") else f".{extension}"


def _infer_legacy_capability(parser: DocumentParser) -> ParserCapability:
    capability = getattr(parser, "capability", None)
    if isinstance(capability, ParserCapability):
        return capability
    return ParserCapability(
        parser_id=parser.parser_id,
        supported_formats=frozenset(
            normalize_extension(item).removeprefix(".") for item in parser.supported_extensions
        ),
        extraction_capabilities=frozenset(),
        supported_options=frozenset(field.name for field in fields(ParseOptions)),
        parser_version="legacy",
    )
