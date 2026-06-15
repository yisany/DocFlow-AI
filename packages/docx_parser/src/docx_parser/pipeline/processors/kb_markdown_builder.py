from __future__ import annotations

import re


def build_kb_markdown(
    readme_markdown: str,
    image_refs: list[dict[str, object]],
    image_decisions: list[dict[str, object]],
    image_knowledge_blocks: list[dict[str, object]],
) -> str:
    decisions_by_ref = {
        item.get("ref_id"): item for item in image_decisions if isinstance(item, dict)
    }
    blocks_by_ref = {
        item.get("ref_id"): item for item in image_knowledge_blocks if isinstance(item, dict)
    }
    insertions: dict[int, list[str]] = {}
    lines = readme_markdown.splitlines()
    used_refs: set[object] = set()
    for ref in image_refs:
        ref_id = ref.get("ref_id")
        decision = decisions_by_ref.get(ref_id, {})
        block = blocks_by_ref.get(ref_id, {})
        markdown = str(block.get("markdown") or "").strip()
        if not markdown or decision.get("block_type") == "none":
            continue
        line_index = locate_ref_line(lines, ref)
        if line_index is None:
            continue
        insert_at = locate_caption_line(lines, line_index, ref)
        insertions.setdefault(insert_at, []).append(markdown)
        used_refs.add(ref_id)

    output_lines: list[str] = []
    for idx, line in enumerate(lines):
        cleaned_line = strip_image_references_from_line(line)
        if cleaned_line.strip() or not line.strip():
            output_lines.append(cleaned_line)
        for markdown in insertions.get(idx, []):
            output_lines.append("")
            output_lines.extend(markdown.splitlines())
    return "\n".join(output_lines).rstrip() + "\n"


def strip_image_references(markdown: str) -> str:
    """Remove image embeds from knowledge-base Markdown while keeping surrounding text."""

    output_lines = []
    for line in markdown.splitlines():
        cleaned = strip_image_references_from_line(line)
        if line.strip() and not cleaned.strip():
            continue
        output_lines.append(cleaned.rstrip())
    return "\n".join(output_lines).rstrip() + "\n"


def strip_image_references_from_line(line: str) -> str:
    cleaned = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", line)
    cleaned = re.sub(r"<\s*img\b[^>]*>", "", cleaned, flags=re.IGNORECASE)
    return cleaned.rstrip()


def locate_ref_line(lines: list[str], ref: dict[str, object]) -> int | None:
    raw = str(ref.get("markdown_raw") or "").strip()
    path = str(ref.get("normalized_path") or ref.get("path") or "").replace("\\", "/")
    if raw:
        for idx, line in enumerate(lines):
            if line.strip() == raw:
                return idx
    if path:
        for idx, line in enumerate(lines):
            if path in line.replace("\\", "/"):
                return idx
    line_no = ref.get("markdown_line")
    if isinstance(line_no, int) and 1 <= line_no <= len(lines):
        return line_no - 1
    return None


def locate_caption_line(lines: list[str], image_line_index: int, ref: dict[str, object]) -> int:
    caption_position = ref.get("caption_position")
    if caption_position and caption_position != "after":
        return image_line_index
    caption_line = ref.get("caption_line")
    if isinstance(caption_line, int) and caption_line > 0:
        idx = caption_line - 1
        if 0 <= idx < len(lines):
            return idx
    idx = image_line_index + 1
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    if idx < len(lines) and is_caption_line(lines[idx].strip(), ref):
        return idx
    return image_line_index


def is_caption_line(text: str, ref: dict[str, object]) -> bool:
    alt = str(ref.get("alt") or "").strip()
    caption = str(ref.get("caption") or "").strip()
    if text and text in {alt, caption}:
        return True
    return bool(re.match(r"^(图|表)\s*\d+([.．:：、\s].*)?$", text))
