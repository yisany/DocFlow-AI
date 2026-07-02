from dataclasses import dataclass
from pathlib import Path

from docflow_shared import UserAction
from document_parser import (
    BlockType,
    ExtractedBlock,
    ExtractedDocument,
    ExtractionCapability,
    ExtractorCapability,
    ParseOptions,
    ParseResult,
    PipelineError,
    PipelineStage,
    PreflightResult,
    SourceLocation,
    SourceLocationKind,
    SourceSpan,
)
from document_parser.artifacts import write_text_artifacts


class TextEncodingError(ValueError):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.pipeline_error = PipelineError(
            stage=PipelineStage.PREFLIGHT_FAILED,
            code="unsupported_text_encoding",
            message=message,
            retryable=False,
            user_action=UserAction.CHECK_FILE_ENCODING,
        )


@dataclass(frozen=True, slots=True)
class TextProbeLimits:
    max_file_bytes: int = 5 * 1024 * 1024
    max_sampled_bytes: int = 16_000
    max_sampled_chars: int = 8_000

    def __post_init__(self) -> None:
        if min(self.max_file_bytes, self.max_sampled_bytes, self.max_sampled_chars) <= 0:
            raise ValueError("TXT probe limits must be positive")


class TextParser:
    extractor_id = "text"
    format = "txt"
    supported_extensions = frozenset({".txt"})
    capability = ExtractorCapability(
        extractor_id="text",
        supported_doc_types=frozenset({"txt"}),
        extraction_capabilities=frozenset(
            {
                ExtractionCapability.PARAGRAPHS,
                ExtractionCapability.SOURCE_LOCATION,
                ExtractionCapability.SOURCE_SPAN,
                ExtractionCapability.METADATA,
            }
        ),
        supported_options=frozenset({"create_zip", "parser_id", "title"}),
        extractor_version="1",
    )

    def supports(self, source_path: Path) -> bool:
        return source_path.suffix.lower() in self.supported_extensions

    def probe(self, source_path: Path, limits: TextProbeLimits | None = None) -> PreflightResult:
        limits = limits or TextProbeLimits()
        data = _read_text_bytes(source_path, limits.max_file_bytes)
        encoding, text = _decode_text(data[: limits.max_sampled_bytes], allow_partial=True)
        return PreflightResult(
            format="txt",
            content_features={
                "title": "",
                "heading_samples": [],
                "table_count": 0,
                "encoding": encoding,
            },
            sampled_text=text[: limits.max_sampled_chars],
        )

    def extract(self, source_path: Path) -> ExtractedDocument:
        data = _read_text_bytes(source_path)
        encoding, text = _decode_text(data)
        blocks = []
        cursor = 0
        paragraph_index = 0
        for segment in text.split("\n\n"):
            start = text.find(segment, cursor)
            cursor = start + len(segment) + 2
            content = segment.strip()
            if not content:
                continue
            content_start = start + len(segment) - len(segment.lstrip())
            blocks.append(
                ExtractedBlock(
                    block_id=f"paragraph-{paragraph_index}",
                    type=BlockType.PARAGRAPH,
                    order_index=len(blocks),
                    text=content,
                    source_location=SourceLocation(
                        SourceLocationKind.PARAGRAPH, index=paragraph_index
                    ),
                    source_span=SourceSpan(content_start, content_start + len(content)),
                )
            )
            paragraph_index += 1
        return ExtractedDocument(
            blocks=tuple(blocks),
            source_metadata={
                "format": "txt",
                "encoding": encoding,
                "extraction_capabilities": sorted(self.capability.extraction_capabilities),
            },
        )

    def parse(
        self, source_path: Path, output_dir: Path, options: ParseOptions
    ) -> ParseResult:
        parser_id = options.parser_id or "generic"
        if parser_id != "generic":
            raise ValueError("TextParser only supports the generic parser")
        document = self.extract(source_path)
        title = options.title or source_path.stem
        body = "\n\n".join(block.text for block in document.blocks)
        return write_text_artifacts(
            extractor_id=self.extractor_id,
            source_path=source_path,
            output_dir=output_dir,
            markdown=f"# {title}\n\n{body}\n",
            document=document,
            create_zip=options.create_zip,
        )


def _read_text_bytes(source_path: Path, max_file_bytes: int = 5 * 1024 * 1024) -> bytes:
    source_path = source_path.resolve()
    if source_path.suffix.lower() != ".txt":
        raise ValueError("Text parser only accepts .txt files")
    if not source_path.exists():
        raise FileNotFoundError(f"Text source does not exist: {source_path}")
    if source_path.stat().st_size > max_file_bytes:
        raise ValueError("Text file exceeds the size limit")
    return source_path.read_bytes()


def _decode_text(data: bytes, *, allow_partial: bool = False) -> tuple[str, str]:
    if data.startswith(b"\xff\xfe"):
        encoding = "utf-16-le"
    elif data.startswith(b"\xfe\xff"):
        encoding = "utf-16-be"
    else:
        encoding = "utf-8-sig"
    try:
        text = data.decode(encoding)
    except UnicodeDecodeError as exc:
        if allow_partial and exc.reason == "unexpected end of data":
            text = data[: exc.start].decode(encoding)
        else:
            raise TextEncodingError("TXT must use UTF-8 or BOM-marked UTF-16") from exc
    if "\x00" in text or "\ufffd" in text:
        raise TextEncodingError("TXT contains suspicious undecodable characters")
    normalized = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    return encoding, normalized
