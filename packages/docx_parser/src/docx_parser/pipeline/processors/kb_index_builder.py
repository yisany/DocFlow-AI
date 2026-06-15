from __future__ import annotations

import re
from pathlib import Path

from docx_parser.pipeline.processors.markdown_structure import (
    has_effective_parent_overview,
    normalize_overview_text,
    parse_heading_nodes,
)


def build_kb_indexes(
    document_meta: dict[str, object],
    readme_kb_markdown: str,
    image_refs: list[dict[str, object]],
    image_vision_results: list[dict[str, object]],
    image_decisions: list[dict[str, object]],
    image_knowledge_blocks: list[dict[str, object]],
    assets_manifest: list[dict[str, object]] | None = None,
) -> dict[str, object]:
    references = build_reference_records(
        image_refs, image_vision_results, image_decisions, image_knowledge_blocks
    )
    return {
        "images_json": build_images_json(document_meta, references, assets_manifest or []),
        "chunks_json": build_text_chunks(
            document_meta, readme_kb_markdown, references, assets_manifest or []
        ),
    }


def build_reference_records(
    image_refs: list[dict[str, object]],
    image_vision_results: list[dict[str, object]],
    image_decisions: list[dict[str, object]],
    image_knowledge_blocks: list[dict[str, object]],
) -> list[dict[str, object]]:
    decisions_by_ref = {
        item.get("ref_id"): item for item in image_decisions if isinstance(item, dict)
    }
    blocks_by_ref = {
        item.get("ref_id"): item for item in image_knowledge_blocks if isinstance(item, dict)
    }
    records = []
    for ref in image_refs:
        ref_id = ref.get("ref_id", "")
        path = normalize_path(str(ref.get("normalized_path") or ref.get("path") or ""))
        decision = decisions_by_ref.get(ref_id, {})
        block = blocks_by_ref.get(ref_id, {})
        records.append(
            {
                "ref_id": ref_id,
                "alt": ref.get("alt", ""),
                "caption": ref.get("caption") or ref.get("alt", ""),
                "label_type": ref.get("label_type", "unknown"),
                "label_number": ref.get("label_number", ""),
                "section_path": ref.get("section_path", ""),
                "markdown_line": ref.get("markdown_line"),
                "source_context": ref.get("source_context", {}) or {},
                "description": str(block.get("description") or ""),
                "ocr_text": "",
                "ocr_confidence": 0,
                "should_vectorize": bool(decision.get("should_vectorize")),
                "needs_human_review": bool(decision.get("needs_human_review")),
                "issues": decision.get("issues", []) or [],
                "image_id": ref.get("image_id") or Path(path).stem,
                "path": path,
                "final_type": decision.get("final_type", "unknown"),
                "block_type": decision.get("block_type", "none"),
            }
        )
    return records


def build_images_json(
    document_meta: dict[str, object],
    references: list[dict[str, object]],
    assets_manifest: list[dict[str, object]] | None = None,
) -> list[dict[str, object]]:
    refs_by_path: dict[str, list[dict[str, object]]] = {}
    for ref in references:
        refs_by_path.setdefault(str(ref.get("path") or ""), []).append(ref)
    images = []
    paths: list[str] = []
    assets_by_path = {}
    for asset in assets_manifest or []:
        path = normalize_path(str(asset.get("normalized_path") or asset.get("path") or ""))
        if path:
            assets_by_path[path] = asset
            paths.append(path)
    for path in refs_by_path:
        if path not in paths:
            paths.append(path)
    for path in paths:
        refs = refs_by_path.get(path, [])
        asset = assets_by_path.get(path, {})
        if not refs:
            image_type = classify_unreferenced_asset(asset, path)
            images.append(
                {
                    "doc_id": document_meta.get("doc_id", ""),
                    "image_id": asset.get("image_id") or Path(path).stem,
                    "path": path,
                    "filename": asset.get("filename") or Path(path).name,
                    "final_type": image_type,
                    "type": image_type,
                    "description": "原始页面截图备份，不参与向量化。"
                    if image_type == "page_backup"
                    else "未在 README.md 中引用，不参与向量化。",
                    "keywords": [],
                    "should_vectorize": False,
                    "needs_human_review": False,
                    "references": [],
                }
            )
            continue
        vector_refs = [ref for ref in refs if ref.get("should_vectorize")]
        type_source = vector_refs[0] if vector_refs else refs[0]
        images.append(
            {
                "doc_id": document_meta.get("doc_id", ""),
                "image_id": refs[0].get("image_id") or Path(path).stem,
                "path": path,
                "filename": Path(path).name,
                "final_type": type_source.get("final_type", "unknown"),
                "type": type_source.get("final_type", "unknown"),
                "description": first_non_empty(ref.get("description") for ref in refs),
                "keywords": merge_keywords(refs),
                "should_vectorize": any(bool(ref.get("should_vectorize")) for ref in refs),
                "needs_human_review": any(bool(ref.get("needs_human_review")) for ref in refs),
                "references": [
                    {
                        "ref_id": ref.get("ref_id", ""),
                        "alt": ref.get("alt", ""),
                        "caption": ref.get("caption", ""),
                        "label_type": ref.get("label_type", "unknown"),
                        "label_number": ref.get("label_number", ""),
                        "section_path": ref.get("section_path", ""),
                        "markdown_line": ref.get("markdown_line"),
                        "source_context": ref.get("source_context", {}) or {},
                        "description": ref.get("description", ""),
                        "should_vectorize": bool(ref.get("should_vectorize")),
                        "needs_human_review": bool(ref.get("needs_human_review")),
                        "block_type": ref.get("block_type", "none"),
                        "issues": ref.get("issues", []) or [],
                    }
                    for ref in refs
                ],
            }
        )
    return images


def classify_unreferenced_asset(asset: dict[str, object], path: str) -> str:
    filename = str(asset.get("filename") or Path(path).name).lower()
    if asset.get("is_page_backup") or Path(path).stem.startswith("page-"):
        return "page_backup"
    if any(
        word in filename or word in path.lower()
        for word in ["logo", "header", "footer", "decorative"]
    ):
        return "ignore"
    return "unknown"


def build_text_chunks(
    document_meta: dict[str, object],
    readme_kb_markdown: str,
    references: list[dict[str, object]],
    assets_manifest: list[dict[str, object]] | None = None,
) -> list[dict[str, object]]:
    chunks = []
    headings: list[tuple[int, str]] = []
    current_lines: list[str] = []
    for line in readme_kb_markdown.splitlines():
        heading_match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if heading_match:
            if headings or current_lines:
                chunks.append(
                    build_chunk(document_meta, len(chunks) + 1, headings, current_lines, references)
                )
            level = len(heading_match.group(1))
            headings = [item for item in headings if item[0] < level]
            headings.append((level, heading_match.group(2)))
            current_lines = [line]
        else:
            current_lines.append(line)
    if headings or current_lines:
        chunks.append(
            build_chunk(document_meta, len(chunks) + 1, headings, current_lines, references)
        )
    chunks.extend(
        build_section_overview_chunks(document_meta, readme_kb_markdown, references, len(chunks))
    )
    chunks.extend(build_page_trace_chunks(document_meta, assets_manifest or [], len(chunks)))
    return chunks


def build_chunk(
    document_meta: dict[str, object],
    index: int,
    headings: list[tuple[int, str]],
    lines: list[str],
    references: list[dict[str, object]],
) -> dict[str, object]:
    content = "\n".join(lines).strip()
    section_path = " / ".join(title for _, title in headings)
    image_refs = []
    for ref in references:
        path = str(ref.get("path") or "")
        if not path or path not in content or ref.get("final_type") in {"page_backup", "ignore"}:
            continue
        image_refs.append(
            {
                "ref_id": ref.get("ref_id", ""),
                "image_id": ref.get("image_id") or Path(path).stem,
                "path": path,
                "caption": ref.get("caption") or ref.get("alt", ""),
                "should_show": True,
                "should_vectorize": bool(ref.get("should_vectorize")),
                "needs_human_review": bool(ref.get("needs_human_review")),
            }
        )
    return {
        "chunk_id": f"chunk-{index:03d}",
        "doc_id": document_meta.get("doc_id", ""),
        "section_title": headings[-1][1] if headings else "",
        "section_path": section_path,
        "chunk_type": "section_text",
        "content": content,
        "image_refs": image_refs,
        "source_file": "README.kb.md",
    }


def build_section_overview_chunks(
    document_meta: dict[str, object],
    readme_kb_markdown: str,
    references: list[dict[str, object]],
    offset: int,
) -> list[dict[str, object]]:
    chunks = []
    for node in parse_heading_nodes(readme_kb_markdown):
        if int(node.get("level") or 0) == 1 or not node.get("has_children"):
            continue
        overview = normalize_overview_text(str(node.get("overview_text") or ""))
        if not has_effective_parent_overview(overview):
            continue
        chunks.append(
            {
                "chunk_id": f"chunk-overview-{len(chunks) + offset + 1:03d}",
                "doc_id": document_meta.get("doc_id", ""),
                "section_title": node.get("title", ""),
                "section_path": node.get("section_path", ""),
                "chunk_type": "section_overview",
                "content": overview,
                "image_refs": find_direct_overview_image_refs(
                    str(node.get("overview_text") or ""), references
                ),
                "source_file": "README.kb.md",
                "should_vectorize": True,
            }
        )
    return chunks


def find_direct_overview_image_refs(
    overview_text: str, references: list[dict[str, object]]
) -> list[dict[str, object]]:
    refs = []
    for ref in references:
        path = str(ref.get("path") or "")
        if not path or path not in overview_text:
            continue
        if ref.get("final_type") in {"page_backup", "ignore"}:
            continue
        refs.append(
            {
                "ref_id": ref.get("ref_id", ""),
                "image_id": ref.get("image_id") or Path(path).stem,
                "path": path,
                "should_show": True,
                "should_vectorize": bool(ref.get("should_vectorize")),
                "needs_human_review": bool(ref.get("needs_human_review")),
            }
        )
    return refs


def build_page_trace_chunks(
    document_meta: dict[str, object],
    assets_manifest: list[dict[str, object]],
    offset: int,
) -> list[dict[str, object]]:
    chunks = []
    for asset in assets_manifest:
        path = normalize_path(str(asset.get("normalized_path") or asset.get("path") or ""))
        if not (asset.get("is_page_backup") or Path(path).stem.startswith("page-")):
            continue
        chunks.append(
            {
                "chunk_id": f"chunk-page-{len(chunks) + offset + 1:03d}",
                "doc_id": document_meta.get("doc_id", ""),
                "chunk_type": "page_trace",
                "section_path": f"原始页面预览 / {Path(path).stem}",
                "content": "原始页面截图，仅用于版式回溯，不参与默认向量化。",
                "image_refs": [
                    {
                        "image_id": asset.get("image_id") or Path(path).stem,
                        "path": path,
                        "should_show": True,
                        "should_vectorize": False,
                        "needs_human_review": False,
                    }
                ],
                "source_file": path,
            }
        )
    return chunks


def first_non_empty(values: object, *extra_values: object) -> str:
    iterable = (values, *extra_values) if extra_values else values
    for value in iterable:
        text = str(value or "").strip()
        if text:
            return text
    return ""


def normalize_ocr_text(value: object) -> str:
    if isinstance(value, list):
        return "\n".join(str(item).strip() for item in value if str(item).strip())
    return str(value or "").strip()


def merge_keywords(references: list[dict[str, object]]) -> list[str]:
    keywords = []
    for ref in references:
        for issue in ref.get("issues", []) or []:
            if isinstance(issue, dict) and issue.get("type"):
                continue
        for text in str(ref.get("description") or "").replace("，", " ").replace("。", " ").split():
            if 2 <= len(text) <= 20 and text not in keywords:
                keywords.append(text)
    return keywords[:12]


def normalize_path(path: str) -> str:
    return path.strip().replace("\\", "/").removeprefix("./")
