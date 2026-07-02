import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from document_parser.extracted import ExtractedDocument
from document_parser.models import ParseResult


def write_text_artifacts(
    *,
    extractor_id: str,
    source_path: Path,
    output_dir: Path,
    markdown: str,
    document: ExtractedDocument,
    create_zip: bool,
) -> ParseResult:
    source_path = source_path.resolve()
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    markdown_path = output_dir / f"{source_path.stem}.md"
    manifest_path = output_dir / "extracted.json"
    markdown_path.write_text(markdown, encoding="utf-8")
    manifest_path.write_text(
        json.dumps(_document_payload(document), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    artifacts = [markdown_path, manifest_path]
    if create_zip:
        zip_path = output_dir.with_suffix(".zip")
        with ZipFile(zip_path, "w", compression=ZIP_DEFLATED) as archive:
            archive.write(markdown_path, markdown_path.name)
            archive.write(manifest_path, manifest_path.name)
        artifacts.append(zip_path)
    return ParseResult(
        extractor_id=extractor_id,
        source_path=source_path,
        output_dir=output_dir,
        primary_markdown=markdown_path,
        artifacts=tuple(artifacts),
        metadata={"parser_id": "generic", "block_count": len(document.blocks)},
    )


def _document_payload(document: ExtractedDocument) -> dict[str, object]:
    return {
        "blocks": [
            {
                "block_id": block.block_id,
                "type": block.type.value,
                "order_index": block.order_index,
                "text": block.text,
                "level": block.level,
                "resource_ref": block.resource_ref,
                "source_location": (
                    {
                        "kind": block.source_location.kind.value,
                        "index": block.source_location.index,
                        "reference": block.source_location.reference,
                    }
                    if block.source_location
                    else None
                ),
                "source_span": (
                    {"start": block.source_span.start, "end": block.source_span.end}
                    if block.source_span
                    else None
                ),
            }
            for block in document.blocks
        ],
        "tables": [
            {"resource_id": table.resource_id, "rows": table.rows} for table in document.tables
        ],
        "media": [
            {
                "resource_id": media.resource_id,
                "media_type": media.media_type,
                "source_name": media.source_name,
            }
            for media in document.media
        ],
        "source_metadata": document.source_metadata,
        "warnings": document.warnings,
    }
