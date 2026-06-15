from pathlib import Path
from typing import Protocol

from document_parser.models import ParseOptions, ParseResult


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
