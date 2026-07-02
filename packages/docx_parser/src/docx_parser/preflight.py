from dataclasses import dataclass
from pathlib import Path
from zipfile import BadZipFile

from document_parser import PreflightResult
from docx import Document
from docx.opc.exceptions import PackageNotFoundError


@dataclass(frozen=True, slots=True)
class DocxProbeLimits:
    max_file_bytes: int = 25 * 1024 * 1024
    max_headings: int = 20
    max_paragraphs: int = 40
    max_tables: int = 10
    max_table_rows: int = 20
    max_table_columns: int = 12
    max_sampled_chars: int = 8_000

    def __post_init__(self) -> None:
        if any(
            value <= 0
            for value in (
                self.max_file_bytes,
                self.max_headings,
                self.max_paragraphs,
                self.max_tables,
                self.max_table_rows,
                self.max_table_columns,
                self.max_sampled_chars,
            )
        ):
            raise ValueError("DOCX probe limits must be positive")


def probe_docx(source_path: Path, limits: DocxProbeLimits | None = None) -> PreflightResult:
    limits = limits or DocxProbeLimits()
    source_path = source_path.resolve()
    if source_path.suffix.lower() != ".docx":
        raise ValueError("DOCX probe only accepts .docx files")
    if not source_path.exists():
        raise FileNotFoundError(f"DOCX source does not exist: {source_path}")
    if source_path.stat().st_size > limits.max_file_bytes:
        raise ValueError("DOCX file exceeds the preflight size limit")

    try:
        document = Document(source_path)
    except (BadZipFile, PackageNotFoundError) as exc:
        raise ValueError("invalid DOCX package") from exc
    heading_samples: list[str] = []
    paragraph_samples: list[str] = []
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue
        style_name = paragraph.style.name if paragraph.style else ""
        if _heading_level(style_name or "") is not None:
            if len(heading_samples) < limits.max_headings:
                heading_samples.append(text)
        elif len(paragraph_samples) < limits.max_paragraphs:
            paragraph_samples.append(text)

    table_headers = []
    table_cell_samples: list[str] = []
    for table in document.tables[: limits.max_tables]:
        if not table.rows:
            continue
        table_headers.append(
            [cell.text.strip() for cell in table.rows[0].cells[: limits.max_table_columns]]
        )
        for row in table.rows[: limits.max_table_rows]:
            for cell in row.cells[: limits.max_table_columns]:
                text = cell.text.strip()
                if text:
                    table_cell_samples.append(text)

    sampled_text = "\n".join(
        [*heading_samples, *paragraph_samples, *table_cell_samples]
    )[: limits.max_sampled_chars]
    properties = document.core_properties
    return PreflightResult(
        format="docx",
        content_features={
            "title": properties.title or "",
            "author": properties.author or "",
            "paragraph_count": len(document.paragraphs),
            "heading_samples": heading_samples,
            "table_count": len(document.tables),
            "table_headers": table_headers,
            "image_count": len(document.inline_shapes),
        },
        sampled_text=sampled_text,
    )


def _heading_level(style_name: str) -> int | None:
    normalized = style_name.strip().lower()
    if not normalized.startswith("heading "):
        return None
    suffix = normalized.removeprefix("heading ")
    return int(suffix) if suffix.isdigit() else None
