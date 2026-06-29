from dataclasses import dataclass
from typing import Protocol

from document_parser.extracted import ExtractedDocument
from document_parser.identifiers import (
    ExtractionCapability,
    validate_document_type,
    validate_parser_id,
    validate_profile,
)
from document_parser.models import ParseOptions


@dataclass(frozen=True, slots=True)
class ParserCapability:
    parser_id: str
    supported_formats: frozenset[str]
    extraction_capabilities: frozenset[ExtractionCapability]
    supported_options: frozenset[str]
    parser_version: str

    def __post_init__(self) -> None:
        validate_parser_id(self.parser_id)
        if not self.supported_formats or any(not item for item in self.supported_formats):
            raise ValueError("supported_formats must not be empty")
        _validate_capabilities(self.extraction_capabilities)
        if not self.parser_version:
            raise ValueError("parser_version must not be empty")


@dataclass(frozen=True, slots=True)
class ProfileCapability:
    profile: str
    supported_document_types: frozenset[str]
    required_extraction_capabilities: frozenset[ExtractionCapability]
    optional_extraction_capabilities: frozenset[ExtractionCapability]
    output_semantics: frozenset[str]
    compatible_formats: frozenset[str]
    is_fallback: bool
    processor_version: str

    def __post_init__(self) -> None:
        validate_profile(self.profile)
        for document_type in self.supported_document_types:
            validate_document_type(document_type)
        _validate_capabilities(self.required_extraction_capabilities)
        _validate_capabilities(self.optional_extraction_capabilities)
        if self.required_extraction_capabilities & self.optional_extraction_capabilities:
            raise ValueError("required and optional capabilities must not overlap")
        if not self.supported_document_types or not self.compatible_formats:
            raise ValueError("profile document types and formats must not be empty")
        if not self.processor_version:
            raise ValueError("processor_version must not be empty")

    def is_compatible_with(self, parser: ParserCapability, format: str) -> bool:
        return (
            format in self.compatible_formats
            and format in parser.supported_formats
            and self.required_extraction_capabilities <= parser.extraction_capabilities
        )


class ProfileProcessor(Protocol):
    capability: ProfileCapability

    def process(self, document: ExtractedDocument, options: ParseOptions) -> ExtractedDocument: ...


def _validate_capabilities(capabilities: frozenset[ExtractionCapability]) -> None:
    if not isinstance(capabilities, frozenset) or any(
        not isinstance(item, ExtractionCapability) for item in capabilities
    ):
        raise ValueError("capabilities must contain only ExtractionCapability values")
