from dataclasses import dataclass
from typing import Protocol

from document_parser.extracted import ExtractedDocument
from document_parser.identifiers import ExtractionCapability, validate_parser_id
from document_parser.models import ParseOptions


@dataclass(frozen=True, slots=True)
class ExtractorCapability:
    extractor_id: str
    supported_doc_types: frozenset[str]
    extraction_capabilities: frozenset[ExtractionCapability]
    supported_options: frozenset[str]
    extractor_version: str

    def __post_init__(self) -> None:
        validate_parser_id(self.extractor_id)
        if not self.supported_doc_types or any(not item for item in self.supported_doc_types):
            raise ValueError("supported_doc_types must not be empty")
        _validate_capabilities(self.extraction_capabilities)
        if not self.extractor_version:
            raise ValueError("extractor_version must not be empty")


@dataclass(frozen=True, slots=True)
class ParserCapability:
    parser_id: str
    supported_doc_types: frozenset[str]
    required_extraction_capabilities: frozenset[ExtractionCapability]
    optional_extraction_capabilities: frozenset[ExtractionCapability]
    output_semantics: frozenset[str]
    is_fallback: bool
    parser_version: str

    def __post_init__(self) -> None:
        validate_parser_id(self.parser_id)
        if not self.supported_doc_types:
            raise ValueError("supported_doc_types must not be empty")
        _validate_capabilities(self.required_extraction_capabilities)
        _validate_capabilities(self.optional_extraction_capabilities)
        if self.required_extraction_capabilities & self.optional_extraction_capabilities:
            raise ValueError("required and optional capabilities must not overlap")
        if not self.parser_version:
            raise ValueError("parser_version must not be empty")

    def is_compatible_with(self, extractor: ExtractorCapability, doc_type: str) -> bool:
        return (
            doc_type in self.supported_doc_types
            and doc_type in extractor.supported_doc_types
            and self.required_extraction_capabilities <= extractor.extraction_capabilities
        )


class ParserProcessor(Protocol):
    capability: ParserCapability

    def process(self, document: ExtractedDocument, options: ParseOptions) -> ExtractedDocument: ...


def _validate_capabilities(capabilities: frozenset[ExtractionCapability]) -> None:
    if not isinstance(capabilities, frozenset) or any(
        not isinstance(item, ExtractionCapability) for item in capabilities
    ):
        raise ValueError("capabilities must contain only ExtractionCapability values")
