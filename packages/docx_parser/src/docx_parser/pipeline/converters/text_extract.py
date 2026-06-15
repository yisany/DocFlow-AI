from __future__ import annotations

import shutil
from pathlib import Path

from .html_markdown import clean_cell_text, html_to_markdown
from .image_extract import extract_docx_images
from .office_convert import run_command

try:
    import mammoth
except ImportError:  # pragma: no cover
    mammoth = None

try:
    from docx import Document
except ImportError:  # pragma: no cover
    Document = None


def extract_with_pandoc(docx_file: Path, raw_md_path: Path, media_dir: Path) -> bool:
    pandoc = shutil.which("pandoc")
    if not pandoc:
        return False
    media_dir.mkdir(parents=True, exist_ok=True)
    html_path = raw_md_path.with_suffix(".pandoc.html")
    run_command(
        [
            pandoc,
            str(docx_file),
            "-f",
            "docx",
            "-t",
            "html",
            "--wrap=none",
            "-o",
            str(html_path),
            f"--extract-media={media_dir}",
        ]
    )
    raw_md_path.write_text(
        html_to_markdown(html_path.read_text(encoding="utf-8")), encoding="utf-8"
    )
    return True


def extract_with_mammoth_fallback(docx_file: Path, assets_dir: Path) -> str:
    if mammoth is None:
        fallback = extract_plain_text_fallback(docx_file)
        if fallback.strip():
            extract_docx_images(docx_file, assets_dir)
            return fallback
        raise RuntimeError("缺少 mammoth，请先 pip install -r requirements.txt")

    image_counter = {"value": 1}

    def convert_image(image):
        with image.open() as image_bytes:
            content_type = image.content_type or "image/png"
            ext = content_type.split("/")[-1].replace("jpeg", "jpg")
            out_name = f"figure-{image_counter['value']:02d}.{ext}"
            out_path = assets_dir / out_name
            out_path.write_bytes(image_bytes.read())
            image_counter["value"] += 1
            return {"src": f"assets/{out_name}"}

    with docx_file.open("rb") as f:
        result = mammoth.convert_to_html(f, convert_image=mammoth.images.img_element(convert_image))
    md = html_to_markdown(result.value)
    messages = [str(m) for m in result.messages]
    if messages:
        md += "\n\n<!-- Mammoth conversion messages:\n" + "\n".join(messages) + "\n-->\n"
    return md


def extract_docx_structure(docx_file: Path) -> dict[str, object]:
    if Document is None:
        return {"paragraphs": [], "tables": []}
    doc = Document(str(docx_file))
    paragraphs = []
    for idx, paragraph in enumerate(doc.paragraphs, start=1):
        text = paragraph.text.strip()
        if text:
            paragraphs.append(
                {
                    "index": idx,
                    "text": text,
                    "style": paragraph.style.name if paragraph.style else "",
                }
            )
    tables = []
    for idx, table in enumerate(doc.tables, start=1):
        rows = []
        for row in table.rows:
            rows.append([clean_cell_text(cell.text.strip()) for cell in row.cells])
        if rows:
            tables.append({"index": idx, "rows": rows})
    return {"paragraphs": paragraphs, "tables": tables}


def extract_plain_text_fallback(docx_file: Path) -> str:
    if Document is None:
        return ""
    doc = Document(str(docx_file))
    parts: list[str] = []
    for p in doc.paragraphs:
        txt = p.text.strip()
        if txt:
            parts.append(txt)
    for table in doc.tables:
        rows = []
        for row in table.rows:
            rows.append([clean_cell_text(cell.text.strip()) for cell in row.cells])
        if rows:
            width = max(len(r) for r in rows)
            rows = [r + [""] * (width - len(r)) for r in rows]
            parts.append("| " + " | ".join(rows[0]) + " |")
            parts.append("| " + " | ".join(["---"] * width) + " |")
            for row in rows[1:]:
                parts.append("| " + " | ".join(row) + " |")
            parts.append("")
    return "\n\n".join(parts).strip() + "\n"
