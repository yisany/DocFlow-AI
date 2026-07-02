from __future__ import annotations

import json
import os
import re
from pathlib import Path

from docx_parser.pipeline.processors.markdown_structure import (
    find_missing_parent_overviews,
    find_weak_parent_overviews,
)

IMAGE_PATH_PLACEHOLDERS = {"path"}


def validate_markdown(
    output_dir: Path,
    markdown_name: str = "README.md",
    require_pages: bool = False,
    require_sections: bool = True,
) -> None:
    md_path = output_dir / markdown_name
    if not md_path.exists():
        raise FileNotFoundError(f"{markdown_name} 不存在")
    text = md_path.read_text(encoding="utf-8")
    if not text.strip():
        raise ValueError(f"{markdown_name} 为空")
    if not re.search(r"^#\s+", text, flags=re.MULTILINE):
        raise ValueError(f"{markdown_name} 缺少一级标题")
    if require_sections and not re.search(r"^##\s+", text, flags=re.MULTILINE):
        raise ValueError(f"{markdown_name} 缺少正文章节")
    assets_dir = output_dir / "assets"
    if not assets_dir.exists():
        raise FileNotFoundError("assets/ 目录不存在")
    missing = []
    for image_path in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text):
        if image_path.startswith(("http://", "https://")):
            continue
        if image_path.lower() in IMAGE_PATH_PLACEHOLDERS:
            continue
        if not (output_dir / image_path).exists():
            missing.append(image_path)
    if missing:
        raise FileNotFoundError(f"以下图片不存在：{missing}")
    if require_pages and not list(assets_dir.glob("page-*.png")):
        raise FileNotFoundError("启用页面预览时必须生成 assets/page-xx.png")
    if os.environ.get("STRICT_PARENT_SECTION_OVERVIEW", "").lower() in {"1", "true", "yes"}:
        issues = find_missing_parent_overviews(text) + find_weak_parent_overviews(text)
        if issues:
            raise ValueError(f"{markdown_name} 存在父级章节概览问题：{issues}")


def validate_json_file(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"{path.name} 不存在")
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path.name} 不是合法 JSON：{exc}") from exc
