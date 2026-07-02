import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from docflow_shared import UserAction
from document_parser import (
    BlockType,
    ExtractedBlock,
    ExtractedDocument,
    ExtractedMedia,
    ExtractedTable,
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


@dataclass(frozen=True, slots=True)
class MarkdownProbeLimits:
    max_file_bytes: int = 5 * 1024 * 1024
    max_lines: int = 80
    max_sampled_chars: int = 8_000

    def __post_init__(self) -> None:
        if min(self.max_file_bytes, self.max_lines, self.max_sampled_chars) <= 0:
            raise ValueError("Markdown probe limits must be positive")


class MarkdownEncodingError(ValueError):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.pipeline_error = PipelineError(
            stage=PipelineStage.PREFLIGHT_FAILED,
            code="unsupported_markdown_encoding",
            message=message,
            retryable=False,
            user_action=UserAction.CHECK_FILE_ENCODING,
        )


class MarkdownParser:
    extractor_id = "markdown"
    format = "md"
    supported_extensions = frozenset({".md", ".markdown"})
    capability = ExtractorCapability(
        extractor_id="markdown",
        supported_doc_types=frozenset({"md"}),
        extraction_capabilities=frozenset(
            {
                ExtractionCapability.HEADINGS,
                ExtractionCapability.PARAGRAPHS,
                ExtractionCapability.LISTS,
                ExtractionCapability.TABLES_BASIC,
                ExtractionCapability.MEDIA_REF,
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

    def probe(
        self, source_path: Path, limits: MarkdownProbeLimits | None = None
    ) -> PreflightResult:
        limits = limits or MarkdownProbeLimits()
        text = _read_markdown(source_path, limits.max_file_bytes)
        lines = text.splitlines()[: limits.max_lines]
        headings = [match.group(2) for line in lines if (match := _HEADING.match(line))]
        return PreflightResult(
            format="md",
            content_features={
                "title": headings[0] if headings else "",
                "heading_samples": headings,
                "table_count": sum(1 for line in lines if _is_table_row(line)),
            },
            sampled_text="\n".join(lines)[: limits.max_sampled_chars],
        )

    def extract(self, source_path: Path) -> ExtractedDocument:
        text = _read_markdown(source_path)
        return _extract_markdown(text)

    def parse(
        self, source_path: Path, output_dir: Path, options: ParseOptions
    ) -> ParseResult:
        parser_id = options.parser_id or "generic"
        if parser_id != "generic":
            raise ValueError("MarkdownParser only supports the generic parser")
        document = self.extract(source_path)
        title = options.title or source_path.stem
        markdown = text_with_title(_read_markdown(source_path), title)
        return write_text_artifacts(
            extractor_id=self.extractor_id,
            source_path=source_path,
            output_dir=output_dir,
            markdown=markdown,
            document=document,
            create_zip=options.create_zip,
        )


_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_LIST = re.compile(r"^\s*(?:[-+*]|\d+[.)])\s+(.+)$")
_IMAGE = re.compile(r"!\[([^]]*)]\(([^)]+)\)")


def _read_markdown(source_path: Path, max_file_bytes: int = 5 * 1024 * 1024) -> str:
    source_path = source_path.resolve()
    if source_path.suffix.lower() not in MarkdownParser.supported_extensions:
        raise ValueError("Markdown parser only accepts .md or .markdown files")
    if not source_path.exists():
        raise FileNotFoundError(f"Markdown source does not exist: {source_path}")
    if source_path.stat().st_size > max_file_bytes:
        raise ValueError("Markdown file exceeds the size limit")
    try:
        return source_path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise MarkdownEncodingError("Markdown must use UTF-8 encoding") from exc


def _extract_markdown(text: str) -> ExtractedDocument:
    blocks: list[ExtractedBlock] = []
    tables: list[ExtractedTable] = []
    media: list[ExtractedMedia] = []
    warnings: list[str] = []
    offset = 0
    for line_index, raw_line in enumerate(text.splitlines(keepends=True)):
        line = raw_line.rstrip("\r\n")
        stripped = line.strip()
        if not stripped:
            offset += len(raw_line)
            continue
        location = SourceLocation(SourceLocationKind.NODE, reference=f"line:{line_index + 1}")
        span = SourceSpan(offset, offset + len(line))
        heading = _HEADING.match(line)
        list_item = _LIST.match(line)
        image = _IMAGE.search(line)
        if heading:
            blocks.append(
                ExtractedBlock(
                    f"heading-{line_index}",
                    BlockType.HEADING,
                    len(blocks),
                    text=heading.group(2),
                    level=len(heading.group(1)),
                    source_location=location,
                    source_span=span,
                )
            )
        elif _is_table_row(line):
            resource_id = f"table-{len(tables)}"
            cells = tuple(cell.strip() for cell in stripped.strip("|").split("|"))
            tables.append(ExtractedTable(resource_id, rows=(cells,)))
            blocks.append(
                ExtractedBlock(
                    f"table-block-{line_index}",
                    BlockType.TABLE,
                    len(blocks),
                    source_location=location,
                    source_span=span,
                    resource_ref=resource_id,
                )
            )
        elif image:
            target = image.group(2).strip()
            resource_id = f"media-{len(media)}"
            if _unsafe_resource(target):
                warnings.append(f"unsafe or remote markdown resource not loaded: {target}")
            media.append(
                ExtractedMedia(resource_id, "text/uri-list", source_name=target)
            )
            blocks.append(
                ExtractedBlock(
                    f"image-{line_index}",
                    BlockType.IMAGE,
                    len(blocks),
                    text=image.group(1),
                    source_location=location,
                    source_span=span,
                    resource_ref=resource_id,
                )
            )
        else:
            blocks.append(
                ExtractedBlock(
                    f"line-{line_index}",
                    BlockType.LIST if list_item else BlockType.PARAGRAPH,
                    len(blocks),
                    text=list_item.group(1) if list_item else stripped,
                    source_location=location,
                    source_span=span,
                )
            )
        offset += len(raw_line)
    return ExtractedDocument(
        blocks=tuple(blocks),
        tables=tuple(tables),
        media=tuple(media),
        source_metadata={
            "format": "md",
            "extraction_capabilities": sorted(MarkdownParser.capability.extraction_capabilities),
        },
        warnings=tuple(warnings),
    )


def _is_table_row(line: str) -> bool:
    return line.strip().startswith("|") and line.strip().endswith("|") and "|" in line[1:-1]


def _unsafe_resource(target: str) -> bool:
    if target.startswith(("http://", "https://", "//")):
        return True
    path = PurePosixPath(target.replace("\\", "/"))
    return path.is_absolute() or ".." in path.parts


def text_with_title(text: str, title: str) -> str:
    stripped = text.strip()
    return stripped + "\n" if stripped.startswith("# ") else f"# {title}\n\n{stripped}\n"
