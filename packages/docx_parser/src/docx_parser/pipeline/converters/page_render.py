from __future__ import annotations

from pathlib import Path

try:
    import fitz
except ImportError:  # pragma: no cover
    fitz = None


def render_pdf_pages(pdf_file: Path, assets_dir: Path, dpi: int = 160) -> list[dict[str, object]]:
    if fitz is None:
        raise RuntimeError("缺少 PyMuPDF，请先 pip install -r requirements.txt")
    assets_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf_file)
    pages: list[dict[str, object]] = []
    zoom = dpi / 72
    matrix = fitz.Matrix(zoom, zoom)
    try:
        for idx, page in enumerate(doc, start=1):
            pix = page.get_pixmap(matrix=matrix, alpha=False)
            name = f"page-{idx:02d}.png"
            out_path = assets_dir / name
            pix.save(str(out_path))
            pages.append(
                {
                    "page": idx,
                    "path": f"assets/{name}",
                    "width": pix.width,
                    "height": pix.height,
                    "dpi": dpi,
                }
            )
    finally:
        doc.close()
    return pages
