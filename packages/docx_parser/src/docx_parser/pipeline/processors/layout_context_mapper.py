from __future__ import annotations

import re
from pathlib import Path


def build_layout_context_outputs(
    readme_markdown: str,
    assets_manifest: list[dict[str, object]],
    raw_docx: dict[str, object] | None = None,
) -> dict[str, object]:
    """Build deterministic source-layout context records for image assets."""

    readme_refs = parse_readme_image_contexts(readme_markdown)
    contexts = []
    for asset in assets_manifest:
        path = normalize_path(str(asset.get("normalized_path") or asset.get("path") or ""))
        if not path:
            continue
        image_id = str(asset.get("image_id") or asset.get("id") or Path(path).stem)
        readme_ref = readme_refs.get(path, {})
        caption = first_non_empty(
            readme_ref.get("caption"),
            readme_ref.get("alt"),
            find_table_context_caption(raw_docx or {}, image_id, path),
        )
        label_type, label_number = parse_caption_label(caption)
        is_page_backup = bool(asset.get("is_page_backup")) or Path(path).stem.startswith("page-")
        issues = ["page_bbox_unavailable"]
        if not caption:
            issues.append("caption_unavailable")
        if is_page_backup:
            issues.append("page_backup_asset")
        contexts.append(
            {
                "asset_id": image_id,
                "path": path,
                "filename": str(asset.get("filename") or Path(path).name),
                "source_media": normalize_source_media(
                    asset.get("source") or asset.get("source_media")
                ),
                "source_page": None,
                "page_bbox": None,
                "source_table_index": None,
                "source_row_index": None,
                "source_col_index": None,
                "source_column_role": "",
                "nearby_caption": caption,
                "caption_candidates": unique_texts([caption, readme_ref.get("alt")]),
                "label_type": label_type,
                "label_number": label_number,
                "nearby_raw_text": str(readme_ref.get("nearby_text") or ""),
                "possible_related_sections": [readme_ref["section_path"]]
                if readme_ref.get("section_path")
                else [],
                "layout_confidence": estimate_layout_confidence(
                    caption, readme_ref, is_page_backup
                ),
                "issues": issues,
            }
        )
    return {
        "source_image_context_map": contexts,
        "layout_context_report": build_layout_context_report(contexts, assets_manifest),
    }


def parse_readme_image_contexts(readme_markdown: str) -> dict[str, dict[str, object]]:
    refs: dict[str, dict[str, object]] = {}
    headings: list[tuple[int, str]] = []
    lines = readme_markdown.splitlines()
    for idx, line in enumerate(lines):
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if heading:
            level = len(heading.group(1))
            headings = [item for item in headings if item[0] < level]
            headings.append((level, heading.group(2)))
            continue
        for alt, path in iter_image_matches(line):
            normalized_path = normalize_path(path)
            before = collect_nearby_text(lines[:idx], reverse=True)
            after = collect_nearby_text(lines[idx + 1 :])
            caption = bind_caption(alt, before, after)
            refs[normalized_path] = {
                "path": normalized_path,
                "alt": alt,
                "caption": caption,
                "section_path": " / ".join(title for _, title in headings),
                "nearby_text": " ".join(text for text in [before, after] if text),
            }
    return refs


def iter_image_matches(line: str) -> list[tuple[str, str]]:
    matches = re.findall(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", line)
    for img_match in re.finditer(r"<img\b[^>]*>", line, flags=re.IGNORECASE):
        attrs = {
            key.lower(): value
            for key, value in re.findall(
                r"([A-Za-z_:][-A-Za-z0-9_:.]*)\s*=\s*['\"]([^'\"]*)['\"]", img_match.group(0)
            )
        }
        if attrs.get("src"):
            matches.append((attrs.get("alt", ""), attrs["src"]))
    return matches


def bind_caption(alt: object, before: str, after: str) -> str:
    alt_text = str(alt or "").strip()
    if alt_text and not is_weak_caption(alt_text):
        return alt_text
    for text in [last_caption_line(before), first_caption_line(after)]:
        if text:
            return text
    return alt_text


def collect_nearby_text(lines: list[str], reverse: bool = False, limit: int = 4) -> str:
    iterable = reversed(lines) if reverse else iter(lines)
    collected = []
    for line in iterable:
        text = line.strip()
        if not text or text.startswith("![") or text.startswith("<img"):
            continue
        collected.append(text)
        if len(collected) >= limit:
            break
    if reverse:
        collected.reverse()
    return " ".join(collected)


def last_caption_line(text: str) -> str:
    captions = [item for item in split_caption_text(text) if is_labeled_caption(item)]
    return captions[-1] if captions else ""


def first_caption_line(text: str) -> str:
    for item in split_caption_text(text):
        if is_labeled_caption(item):
            return item
    return ""


def split_caption_text(text: str) -> list[str]:
    normalized = re.sub(r"\s+", " ", str(text or "").strip())
    matches = list(re.finditer(r"(图|表)\s*\d+([.．:：、\s])", normalized))
    if not matches:
        return [normalized] if normalized else []
    parts = []
    for idx, match in enumerate(matches):
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(normalized)
        parts.append(normalized[match.start() : end].strip())
    return [part for part in parts if part]


def find_table_context_caption(raw_docx: dict[str, object], image_id: str, path: str) -> str:
    needle_values = {image_id, Path(path).name, path}
    for table in raw_docx.get("tables", []) or []:
        for row in table.get("rows", []) or []:
            row_text = " ".join(str(cell or "") for cell in row)
            if any(needle in row_text for needle in needle_values):
                caption = first_caption_line(row_text)
                if caption:
                    return caption
    return ""


def parse_caption_label(text: str) -> tuple[str, str]:
    match = re.match(r"^(图|表)\s*(\d+)", str(text or "").strip())
    if not match:
        return "unknown", ""
    return ("figure" if match.group(1) == "图" else "table", match.group(2))


def is_labeled_caption(text: str) -> bool:
    return bool(re.match(r"^(图|表)\s*\d+([.．:：、\s].*)?$", str(text or "").strip()))


def is_weak_caption(text: str) -> bool:
    normalized = re.sub(r"[\s\-_.]+", "", str(text or "").strip()).lower()
    return bool(
        not normalized
        or normalized in {"图", "图片", "image", "figure", "img"}
        or re.match(r"^(图|表)\d+$", normalized)
        or re.match(r"^figure\d+$", normalized)
        or re.match(r"^figure-\d+$", normalized)
    )


def normalize_source_media(value: object) -> str:
    text = normalize_path(str(value or ""))
    if not text:
        return ""
    if text.startswith("word/media/"):
        return text
    if "/word/media/" in text:
        return text[text.index("word/media/") :]
    if text.startswith("media/"):
        return f"word/{text}"
    return text


def estimate_layout_confidence(
    caption: str, readme_ref: dict[str, object], is_page_backup: bool
) -> float:
    if is_page_backup:
        return 0.2
    if caption and readme_ref.get("section_path"):
        return 0.72
    if caption:
        return 0.55
    return 0.2


def build_layout_context_report(
    contexts: list[dict[str, object]],
    assets_manifest: list[dict[str, object]],
) -> dict[str, object]:
    low_confidence = [item for item in contexts if float(item.get("layout_confidence") or 0) < 0.5]
    return {
        "passed": True,
        "score": max(50, 100 - len(low_confidence) * 5),
        "summary": f"已生成 {len(contexts)} 条原始图文上下文记录。",
        "statistics": {
            "total_assets": len(assets_manifest),
            "mapped_assets": len(contexts),
            "low_confidence_assets": len(low_confidence),
        },
        "issues": [
            {
                "level": "warning",
                "type": "low_layout_confidence",
                "path": item.get("path"),
                "message": "原始版式上下文置信度较低。",
            }
            for item in low_confidence
        ],
    }


def first_non_empty(*values: object) -> str:
    for value in values:
        text = str(value or "").strip()
        if text:
            return text
    return ""


def unique_texts(values: list[object]) -> list[str]:
    texts = []
    for value in values:
        text = str(value or "").strip()
        if text and text not in texts:
            texts.append(text)
    return texts


def normalize_path(path: str) -> str:
    return path.strip().replace("\\", "/").removeprefix("./")
