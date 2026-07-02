from collections.abc import Iterator
from pathlib import Path
from zipfile import BadZipFile

from document_parser import (
    BlockType,
    ExtractedBlock,
    ExtractedDocument,
    ExtractedMedia,
    ExtractedTable,
    ExtractionCapability,
    SourceLocation,
    SourceLocationKind,
)
from docx import Document
from docx.document import Document as DocxDocument
from docx.opc.exceptions import PackageNotFoundError
from docx.oxml.ns import qn
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import Table
from docx.text.paragraph import Paragraph

DOCX_EXTRACTION_CAPABILITIES = frozenset(
    {
        ExtractionCapability.HEADINGS,
        ExtractionCapability.PARAGRAPHS,
        ExtractionCapability.LISTS,
        ExtractionCapability.TABLES_BASIC,
        ExtractionCapability.TABLES_STRUCTURED,
        ExtractionCapability.MEDIA_REF,
        ExtractionCapability.MEDIA_EXTRACT,
        ExtractionCapability.SOURCE_LOCATION,
        ExtractionCapability.METADATA,
    }
)


def extract_docx(source_path: Path) -> ExtractedDocument:
    source_path = source_path.resolve()
    if source_path.suffix.lower() != ".docx":
        raise ValueError("DOCX extractor only accepts .docx files")
    if not source_path.exists():
        raise FileNotFoundError(f"DOCX source does not exist: {source_path}")

    try:
        document = Document(source_path)
    except (BadZipFile, PackageNotFoundError) as exc:
        raise ValueError("invalid DOCX package") from exc
    blocks: list[ExtractedBlock] = []
    tables: list[ExtractedTable] = []
    media_by_id: dict[str, ExtractedMedia] = {}
    paragraph_index = 0
    table_index = 0

    for item in _iter_body_items(document):
        if isinstance(item, Paragraph):
            text = item.text.strip()
            block_type, level = _paragraph_type(item)
            if text:
                blocks.append(
                    ExtractedBlock(
                        block_id=f"paragraph-{paragraph_index}",
                        type=block_type,
                        order_index=len(blocks),
                        text=text,
                        level=level,
                        source_location=SourceLocation(
                            SourceLocationKind.PARAGRAPH, index=paragraph_index
                        ),
                    )
                )
            for relation_id in _paragraph_image_relations(item):
                resource_id = f"media-{relation_id}"
                if resource_id not in media_by_id:
                    part = document.part.related_parts[relation_id]
                    media_by_id[resource_id] = ExtractedMedia(
                        resource_id=resource_id,
                        media_type=part.content_type,
                        source_name=Path(str(part.partname)).name,
                        content=part.blob,
                    )
                blocks.append(
                    ExtractedBlock(
                        block_id=f"image-{paragraph_index}-{relation_id}",
                        type=BlockType.IMAGE,
                        order_index=len(blocks),
                        source_location=SourceLocation(
                            SourceLocationKind.PARAGRAPH, index=paragraph_index
                        ),
                        resource_ref=resource_id,
                    )
                )
            paragraph_index += 1
            continue

        resource_id = f"table-{table_index}"
        tables.append(
            ExtractedTable(
                resource_id=resource_id,
                rows=tuple(
                    tuple(cell.text.strip() for cell in row.cells) for row in item.rows
                ),
            )
        )
        blocks.append(
            ExtractedBlock(
                block_id=f"table-block-{table_index}",
                type=BlockType.TABLE,
                order_index=len(blocks),
                source_location=SourceLocation(SourceLocationKind.TABLE, index=table_index),
                resource_ref=resource_id,
            )
        )
        table_index += 1

    properties = document.core_properties
    return ExtractedDocument(
        blocks=tuple(blocks),
        tables=tuple(tables),
        media=tuple(media_by_id.values()),
        source_metadata={
            "format": "docx",
            "title": properties.title or "",
            "author": properties.author or "",
            "extraction_capabilities": sorted(DOCX_EXTRACTION_CAPABILITIES),
        },
    )


def _iter_body_items(document: DocxDocument) -> Iterator[Paragraph | Table]:
    for child in document.element.body.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, document)
        elif isinstance(child, CT_Tbl):
            yield Table(child, document)


def _paragraph_type(paragraph: Paragraph) -> tuple[BlockType, int | None]:
    style = paragraph.style
    style_name = getattr(style, "name", "") or ""
    normalized = style_name.strip().lower()
    if normalized.startswith("heading "):
        suffix = normalized.removeprefix("heading ")
        if suffix.isdigit():
            return BlockType.HEADING, int(suffix)
    if paragraph._p.xpath("./w:pPr/w:numPr"):
        return BlockType.LIST, None
    return BlockType.PARAGRAPH, None


def _paragraph_image_relations(paragraph: Paragraph) -> tuple[str, ...]:
    relation_ids = []
    for blip in paragraph._p.xpath(".//a:blip"):
        relation_id = blip.get(qn("r:embed"))
        if relation_id:
            relation_ids.append(relation_id)
    return tuple(relation_ids)
