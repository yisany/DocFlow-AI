from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".webp"}


def normalize_asset_names(media_root: Path, assets_dir: Path) -> list[dict[str, object]]:
    assets_dir.mkdir(parents=True, exist_ok=True)
    files = sorted(
        p
        for p in media_root.rglob("*")
        if p.is_file() and p.stat().st_size > 0 and p.suffix.lower() in IMAGE_SUFFIXES
    )
    manifest: list[dict[str, object]] = []
    for idx, src in enumerate(files, start=1):
        suffix = src.suffix.lower() or ".png"
        asset_id = f"figure-{idx:02d}"
        dest = assets_dir / f"{asset_id}{suffix}"
        shutil.copyfile(src, dest)
        manifest.append(
            {
                "id": asset_id,
                "path": f"assets/{dest.name}",
                "source": str(src.relative_to(media_root)),
                "extension": suffix,
                "size": dest.stat().st_size,
            }
        )
    return manifest


def extract_docx_images(docx_file: Path, assets_dir: Path) -> list[dict[str, object]]:
    assets_dir.mkdir(parents=True, exist_ok=True)
    manifest: list[dict[str, object]] = []
    with zipfile.ZipFile(docx_file, "r") as zf:
        media_files = sorted(n for n in zf.namelist() if n.startswith("word/media/"))
        counter = 1
        for media_name in media_files:
            content = zf.read(media_name)
            if not content:
                continue
            suffix = Path(media_name).suffix.lower() or ".png"
            asset_id = f"figure-{counter:02d}"
            out_path = assets_dir / f"{asset_id}{suffix}"
            out_path.write_bytes(content)
            manifest.append(
                {
                    "id": asset_id,
                    "path": f"assets/{out_path.name}",
                    "source": media_name,
                    "extension": suffix,
                    "size": out_path.stat().st_size,
                }
            )
            counter += 1
    return manifest


def rewrite_markdown_image_paths(markdown: str, assets: list[dict[str, object]]) -> str:
    replacements = {
        normalize_slashes(str(item["source"])): str(item["path"])
        for item in assets
        if item.get("source") and item.get("path")
    }

    def replace(match: re.Match[str]) -> str:
        alt = match.group(1)
        path = normalize_slashes(match.group(2))
        new_path = replacements.get(path) or replacements.get(path.lstrip("./"))
        if not new_path:
            file_name = Path(path).name
            for source, dest in replacements.items():
                if Path(source).name == file_name:
                    new_path = dest
                    break
        return f"![{alt}]({new_path or match.group(2)})"

    return re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", replace, markdown)


def normalize_slashes(path: str) -> str:
    return path.replace("\\", "/").lstrip("./")
