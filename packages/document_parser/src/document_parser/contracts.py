from pathlib import Path
from typing import Protocol

from document_parser.capabilities import ParserCapability
from document_parser.extracted import ExtractedDocument
from document_parser.models import ParseOptions, ParseResult
from document_parser.routing import PreflightResult


class DocumentParser(Protocol):
    parser_id: str
    supported_extensions: frozenset[str]

    def supports(self, source_path: Path) -> bool: ...

    def parse(
        self,
        source_path: Path,
        output_dir: Path,
        options: ParseOptions,
    ) -> ParseResult: ...


class DocumentExtractor(Protocol):
    parser_id: str
    supported_extensions: frozenset[str]
    capability: ParserCapability

    def supports(self, source_path: Path) -> bool: ...

    def probe(self, source_path: Path) -> PreflightResult: ...

    def extract(self, source_path: Path) -> ExtractedDocument: ...
