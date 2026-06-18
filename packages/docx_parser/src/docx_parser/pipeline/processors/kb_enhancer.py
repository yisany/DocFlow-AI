from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from docx_parser.pipeline.processors.image_block_generator import build_image_knowledge_blocks
from docx_parser.pipeline.processors.image_candidate_builder import (
    build_image_processing_candidates,
)
from docx_parser.pipeline.processors.image_decision_engine import build_image_decisions
from docx_parser.pipeline.processors.kb_index_builder import build_kb_indexes
from docx_parser.pipeline.processors.kb_markdown_builder import (
    build_kb_markdown,
    strip_image_references,
)
from docx_parser.pipeline.processors.kb_quality_checker import build_kb_quality_review_v2
from docx_parser.pipeline.processors.llm_rewriter import (
    extract_json_object_text,
    prompt_value_to_text,
    render_prompt_template,
)


def build_image_ref_parse_prompt(
    document_meta: dict[str, object],
    readme_markdown: str,
    assets_file_list: list[str],
    optional_file_metadata: list[dict[str, object]] | None = None,
) -> str:
    return render_prompt_template(
        "8_1_图片引用解析与一致性校验.md",
        {
            "document_meta": document_meta,
            "readme_markdown": readme_markdown,
            "assets_file_list": assets_file_list,
            "optional_file_metadata": optional_file_metadata or [],
        },
    )


def build_kb_enhancement_prompt(
    document_meta: dict[str, object],
    readme_markdown: str,
    assets_manifest: list[dict[str, object]],
    image_refs: list[dict[str, object]],
    image_validation: dict[str, object],
    image_vision_results: list[dict[str, object]],
) -> str:
    return render_prompt_template(
        "8_2_图片分类与知识库语义增强.md",
        {
            "document_meta": document_meta,
            "readme_markdown": readme_markdown,
            "assets_manifest": assets_manifest,
            "image_refs": image_refs,
            "image_validation": image_validation,
            "image_vision_results": image_vision_results,
        },
    )


def run_kb_enhancement_pipeline(
    output_dir: Path,
    intermediate_dir: Path,
    readme_markdown: str,
    document_meta: dict[str, object],
    llm_enabled: bool = False,
    source_image_context_map: list[dict[str, object]] | None = None,
    layout_context_report: dict[str, object] | None = None,
    kb_markdown_name: str = "README.kb.md",
) -> dict[str, object]:
    assets_file_list = list_assets_files(output_dir / "assets")
    optional_metadata = collect_image_metadata(output_dir / "assets")
    parse_outputs = build_image_ref_fallback_outputs(
        document_meta=document_meta,
        readme_markdown=readme_markdown,
        assets_file_list=assets_file_list,
        optional_file_metadata=optional_metadata,
        source_image_context_map=source_image_context_map,
    )
    image_processing_candidates = build_image_processing_candidates(
        assets_manifest=parse_outputs["assets_manifest"],
        image_refs=parse_outputs["image_refs"],
        image_validation=parse_outputs["image_validation"],
    )
    image_vision_results: list[dict[str, object]] = []
    image_semantic_checks: list[dict[str, object]] = []
    image_decisions = build_image_decisions(
        image_refs=parse_outputs["image_refs"],
        image_validation=parse_outputs["image_validation"],
        image_processing_candidates=image_processing_candidates,
        image_vision_results=image_vision_results,
        image_semantic_checks=image_semantic_checks,
    )
    image_knowledge_blocks = build_image_knowledge_blocks(
        image_refs=parse_outputs["image_refs"],
        image_vision_results=image_vision_results,
        image_decisions=image_decisions,
    )
    readme_kb = build_kb_markdown(
        readme_markdown=readme_markdown,
        image_refs=parse_outputs["image_refs"],
        image_decisions=image_decisions,
        image_knowledge_blocks=image_knowledge_blocks,
    )
    indexes = build_kb_indexes(
        document_meta=document_meta,
        readme_kb_markdown=readme_kb,
        image_refs=parse_outputs["image_refs"],
        image_vision_results=image_vision_results,
        image_decisions=image_decisions,
        image_knowledge_blocks=image_knowledge_blocks,
        assets_manifest=parse_outputs["assets_manifest"],
    )
    kb_quality_review = build_kb_quality_review_v2(
        readme_kb_markdown=readme_kb,
        images_json=indexes["images_json"],
        chunks_json=indexes["chunks_json"],
        image_validation=parse_outputs["image_validation"],
        image_decisions=image_decisions,
        assets_manifest=parse_outputs["assets_manifest"],
        vision_unavailable=True,
    )
    kb_outputs = {
        "readme_kb_markdown": readme_kb,
        "images_json": indexes["images_json"],
        "chunks_json": indexes["chunks_json"],
        "kb_quality_review": kb_quality_review,
    }
    write_kb_outputs(
        output_dir,
        intermediate_dir,
        parse_outputs,
        image_vision_results,
        kb_outputs,
        document_meta,
        image_processing_candidates=image_processing_candidates,
        image_semantic_checks=image_semantic_checks,
        image_decisions=image_decisions,
        image_knowledge_blocks=image_knowledge_blocks,
        source_image_context_map=source_image_context_map,
        layout_context_report=layout_context_report,
        kb_markdown_name=kb_markdown_name,
    )
    return {
        "parse_outputs": parse_outputs,
        "image_processing_candidates": image_processing_candidates,
        "image_vision_results": image_vision_results,
        "image_semantic_checks": image_semantic_checks,
        "image_decisions": image_decisions,
        "image_knowledge_blocks": image_knowledge_blocks,
        "kb_outputs": kb_outputs,
    }


def enforce_kb_output_contract(
    document_meta: dict[str, object],
    readme_markdown: str,
    parse_outputs: dict[str, object],
    kb_outputs: dict[str, object],
    image_vision_results: list[dict[str, object]] | None = None,
) -> dict[str, object]:
    assets_manifest = parse_outputs.get("assets_manifest", [])
    image_refs = reparse_image_refs_from_readme(readme_markdown, document_meta, assets_manifest)
    references = build_reference_records(
        image_refs,
        parse_outputs.get("image_validation", {}),
        default_should_vectorize=False,
    )
    descriptions = collect_llm_reference_descriptions(kb_outputs.get("images_json", []))
    for ref in references:
        if descriptions.get(ref.get("ref_id")):
            ref["description"] = descriptions[ref.get("ref_id")]
        refresh_reference_type_and_vectorization(ref)
    images_json = build_images_json(document_meta, assets_manifest, references)
    quality_review = build_kb_quality_review(
        assets_manifest=assets_manifest,
        image_refs=image_refs,
        references=references,
        image_validation=parse_outputs.get("image_validation", {}),
        reason="",
    )
    existing_review = kb_outputs.get("kb_quality_review", {})
    if isinstance(existing_review, dict):
        quality_review["summary"] = (
            existing_review.get("summary") or "图片分类与知识库语义增强已完成本地一致性后处理。"
        )
        quality_review["recommendations"] = (
            existing_review.get("recommendations") or quality_review["recommendations"]
        )
    return {
        "readme_kb_markdown": build_readme_kb_markdown(readme_markdown, references),
        "images_json": images_json,
        "kb_quality_review": quality_review,
    }


def reparse_image_refs_from_readme(
    readme_markdown: str,
    document_meta: dict[str, object],
    assets_manifest: object,
) -> list[dict[str, object]]:
    if not isinstance(assets_manifest, list):
        assets_manifest = []
    existing_paths = {
        str(item.get("normalized_path") or item.get("path"))
        for item in assets_manifest
        if isinstance(item, dict)
    }
    return parse_markdown_image_refs(readme_markdown, document_meta, existing_paths)


def build_vision_lookup(
    image_vision_results: list[dict[str, object]],
) -> dict[str, dict[str, object]]:
    lookup = {}
    for item in image_vision_results:
        if isinstance(item, dict) and item.get("path"):
            lookup[normalize_image_path(str(item.get("path")))] = item
    return lookup


def merge_vision_into_reference(ref: dict[str, object], vision: dict[str, object]) -> None:
    if not vision:
        return
    visual_summary = str(vision.get("visual_summary") or "").strip()
    if visual_summary and not ref.get("description"):
        ref["description"] = visual_summary
    ref["ocr_text"] = normalize_ocr_text(vision.get("ocr_text"))
    ref["keywords"] = normalize_keywords(vision.get("detected_objects", []))
    ref["confidence"] = vision.get("confidence", 0) or 0


def normalize_ocr_text(value: object) -> str:
    if isinstance(value, list):
        return "\n".join(str(item).strip() for item in value if str(item).strip())
    return str(value or "").strip()


def refresh_reference_type_and_vectorization(ref: dict[str, object]) -> None:
    ref_type = classify_reference_type(ref)
    if has_logo_evidence(ref):
        ref_type = "ignore"
    ref["type"] = ref_type
    ref["should_vectorize"] = False


def has_logo_evidence(ref: dict[str, object]) -> bool:
    evidence = " ".join(
        [str(ref.get(key) or "") for key in ("description", "ocr_text")]
        + [str(keyword) for keyword in ref.get("keywords", []) or []]
    ).lower()
    return any(
        word in evidence
        for word in ["logo", "标识", "公司名称", "company", "engineering technology"]
    )


def normalize_keywords(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    keywords = []
    for item in value:
        text = str(item).strip()
        if text and text not in keywords:
            keywords.append(text)
    return keywords


def collect_llm_reference_descriptions(images_json: object) -> dict[object, str]:
    descriptions: dict[object, str] = {}
    if not isinstance(images_json, list):
        return descriptions
    for image in images_json:
        if not isinstance(image, dict):
            continue
        image_description = str(image.get("description") or "")
        for ref in image.get("references", []) or []:
            if isinstance(ref, dict) and ref.get("ref_id"):
                descriptions[ref.get("ref_id")] = str(ref.get("description") or image_description)
    return descriptions


def parse_image_ref_outputs(raw_text: str) -> dict[str, object]:
    data = json.loads(extract_json_object_text(raw_text))
    if not isinstance(data, dict):
        raise ValueError("8.1 输出必须是 JSON 对象")
    data.setdefault("assets_manifest", [])
    data.setdefault("image_refs", [])
    data.setdefault("image_validation", {})
    data.setdefault("image_ref_parse_report", {})
    data["image_validation"] = normalize_image_validation(data["image_validation"])
    data["image_ref_parse_report"] = normalize_image_ref_parse_report(
        data["image_ref_parse_report"],
        data["assets_manifest"],
        data["image_refs"],
        data["image_validation"],
    )
    return data


def parse_kb_enhancement_outputs(raw_text: str) -> dict[str, object]:
    data = json.loads(extract_json_object_text(raw_text))
    if not isinstance(data, dict):
        raise ValueError("8.2 输出必须是 JSON 对象")
    data.setdefault("readme_kb_markdown", "")
    data.setdefault("images_json", [])
    data.setdefault("kb_quality_review", {})
    return data


def build_image_ref_fallback_outputs(
    document_meta: dict[str, object],
    readme_markdown: str,
    assets_file_list: list[str],
    optional_file_metadata: list[dict[str, object]] | None = None,
    source_image_context_map: list[dict[str, object]] | None = None,
) -> dict[str, object]:
    metadata_by_path = {str(item.get("path")): item for item in optional_file_metadata or []}
    assets_manifest = [
        build_asset_manifest_item(path, metadata_by_path.get(path, {})) for path in assets_file_list
    ]
    image_refs = parse_markdown_image_refs(
        readme_markdown, document_meta, {item["path"] for item in assets_manifest}
    )
    merge_source_context_into_refs(image_refs, source_image_context_map or [])
    referenced = {str(item["normalized_path"]) for item in image_refs}
    unused_images = [
        {"path": item["path"], "reason": "assets 中存在，但 README.md 未引用"}
        for item in assets_manifest
        if item["path"] not in referenced
    ]
    broken_refs = [
        {
            "ref_id": item["ref_id"],
            "path": item["path"],
            "reason": "README.md 引用了该图片，但 assets 中不存在",
        }
        for item in image_refs
        if not item["exists_in_assets"]
    ]
    duplicated_refs = [
        {
            "ref_id": item["ref_id"],
            "path": item["path"],
            "reason": "同一图片在 README.md 中被多次引用",
        }
        for item in image_refs
        if int(item.get("duplicate_index") or 1) > 1
    ]
    empty_alt_refs = [
        {"ref_id": item["ref_id"], "path": item["path"], "reason": "图片 alt 为空"}
        for item in image_refs
        if not str(item.get("alt") or "").strip()
    ]
    image_validation = {
        "passed": not broken_refs,
        "summary": (
            f"本地规则解析 {len(image_refs)} 个图片引用，"
            f"assets 中共 {len(assets_manifest)} 张图片。"
        ),
        "broken_refs": broken_refs,
        "unused_images": unused_images,
        "duplicated_refs": duplicated_refs,
        "suspicious_refs": [],
        "empty_alt_refs": empty_alt_refs,
        "path_format_issues": [],
        "possible_label_sequence_issues": [],
    }
    page_backup_assets = sum(1 for item in assets_manifest if item.get("is_page_backup"))
    page_backup_refs = sum(1 for item in image_refs if item.get("is_page_backup"))
    return {
        "assets_manifest": assets_manifest,
        "image_refs": image_refs,
        "image_validation": image_validation,
        "image_ref_parse_report": {
            "passed": not broken_refs,
            "score": 90 if not broken_refs else 60,
            "summary": image_validation["summary"],
            "statistics": {
                "total_assets": len(assets_manifest),
                "total_image_refs": len(image_refs),
                "unique_referenced_images": len(referenced),
                "broken_refs": len(broken_refs),
                "unused_images": len(unused_images),
                "duplicated_refs": len(duplicated_refs),
                "empty_alt_refs": len(empty_alt_refs),
                "suspicious_refs": 0,
                "page_backup_assets": page_backup_assets,
                "page_backup_refs": page_backup_refs,
            },
            "recommendations": [],
        },
    }


def merge_source_context_into_refs(
    image_refs: list[dict[str, object]],
    source_image_context_map: list[dict[str, object]],
) -> None:
    context_by_path = {
        normalize_image_path(str(item.get("path") or "")): item
        for item in source_image_context_map
        if isinstance(item, dict) and item.get("path")
    }
    context_by_asset_id = {
        str(item.get("asset_id") or ""): item
        for item in source_image_context_map
        if isinstance(item, dict) and item.get("asset_id")
    }
    for ref in image_refs:
        path = normalize_image_path(str(ref.get("normalized_path") or ref.get("path") or ""))
        context = context_by_path.get(path) or context_by_asset_id.get(
            str(ref.get("image_id") or "")
        )
        ref["context_sources"] = ["markdown"]
        ref["context_confidence"] = float(ref.get("caption_confidence") or 0.5)
        if not context:
            ref["source_context"] = {}
            continue
        ref["source_context"] = build_ref_source_context(context)
        ref["context_sources"] = ["markdown", "docx_layout"]
        layout_confidence = safe_float(context.get("layout_confidence"), 0.2)
        ref["context_confidence"] = round(
            max(float(ref.get("context_confidence") or 0), layout_confidence), 2
        )
        merge_label_from_source_context(ref, context)
        detect_context_conflict(ref, context)


def build_ref_source_context(context: dict[str, object]) -> dict[str, object]:
    return {
        "source_media": context.get("source_media", ""),
        "source_page": context.get("source_page"),
        "source_column_role": context.get("source_column_role", ""),
        "nearby_caption": context.get("nearby_caption", ""),
        "nearby_raw_text": context.get("nearby_raw_text", ""),
        "possible_related_sections": context.get("possible_related_sections", []) or [],
        "layout_confidence": context.get("layout_confidence", 0.2),
    }


def merge_label_from_source_context(ref: dict[str, object], context: dict[str, object]) -> None:
    ref_label_number = str(ref.get("label_number") or "")
    source_label_number = str(context.get("label_number") or "")
    if not ref_label_number and source_label_number:
        ref["label_type"] = context.get("label_type") or ref.get("label_type") or "unknown"
        ref["label_number"] = source_label_number
    if is_weak_image_alt(str(ref.get("caption") or "")) and context.get("nearby_caption"):
        ref["caption"] = context.get("nearby_caption")
        ref["caption_source"] = "source_layout"
        ref["caption_confidence"] = max(
            safe_float(ref.get("caption_confidence"), 0),
            safe_float(context.get("layout_confidence"), 0.2),
        )


def detect_context_conflict(ref: dict[str, object], context: dict[str, object]) -> None:
    ref_label_number = str(ref.get("label_number") or "")
    source_label_number = str(context.get("label_number") or "")
    if ref_label_number and source_label_number and ref_label_number != source_label_number:
        ref.setdefault("issues", []).append(
            {
                "type": "context_conflict",
                "message": "Markdown 图号/表号与原始版式上下文不一致。",
            }
        )


def safe_float(value: object, default: float) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def build_asset_manifest_item(path: str, metadata: dict[str, object]) -> dict[str, object]:
    normalized_path = normalize_image_path(path)
    file_path = Path(normalized_path)
    return {
        "path": path,
        "normalized_path": normalized_path,
        "filename": file_path.name,
        "extension": file_path.suffix.lower(),
        "image_id": file_path.stem,
        "is_page_backup": bool(re.match(r"page-\d+", file_path.stem)),
        "exists_in_assets": True,
        "width": metadata.get("width"),
        "height": metadata.get("height"),
        "size_bytes": metadata.get("size_bytes"),
        "sha256": metadata.get("sha256", ""),
    }


def parse_markdown_image_refs(
    readme_markdown: str,
    document_meta: dict[str, object],
    existing_paths: set[str],
) -> list[dict[str, object]]:
    refs = []
    headings: list[tuple[int, str]] = []
    duplicate_counts: dict[str, int] = {}
    lines = readme_markdown.splitlines()
    for idx, line in enumerate(lines, start=1):
        heading_match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if heading_match:
            level = len(heading_match.group(1))
            headings = [item for item in headings if item[0] < level]
            headings.append((level, heading_match.group(2)))
            continue
        image_matches = list(iter_markdown_image_matches(line)) + list(
            iter_html_image_matches(line)
        )
        for alt, path in image_matches:
            refs.append(
                build_image_ref(
                    ref_index=len(refs) + 1,
                    alt=alt,
                    path=path,
                    raw_line=line,
                    line_no=idx,
                    headings=headings,
                    lines=lines,
                    existing_paths=existing_paths,
                    duplicate_counts=duplicate_counts,
                    document_meta=document_meta,
                )
            )
    return refs


def iter_markdown_image_matches(line: str) -> list[tuple[str, str]]:
    return re.findall(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", line)


def iter_html_image_matches(line: str) -> list[tuple[str, str]]:
    matches = []
    for img_match in re.finditer(r"<img\b[^>]*>", line, flags=re.IGNORECASE):
        attrs = {
            key.lower(): value
            for key, value in re.findall(
                r"([A-Za-z_:][-A-Za-z0-9_:.]*)\s*=\s*['\"]([^'\"]*)['\"]", img_match.group(0)
            )
        }
        src = attrs.get("src", "").strip()
        if src:
            matches.append((attrs.get("alt", ""), src))
    return matches


def build_image_ref(
    ref_index: int,
    alt: str,
    path: str,
    raw_line: str,
    line_no: int,
    headings: list[tuple[int, str]],
    lines: list[str],
    existing_paths: set[str],
    duplicate_counts: dict[str, int],
    document_meta: dict[str, object],
) -> dict[str, object]:
    normalized_path = normalize_image_path(path)
    duplicate_counts[normalized_path] = duplicate_counts.get(normalized_path, 0) + 1
    section_path = " / ".join(title for _, title in headings)
    file_path = Path(normalized_path)
    caption_info = bind_image_caption(alt=alt, line_no=line_no, lines=lines)
    label_type, label_number = parse_caption_label(str(caption_info.get("caption") or alt))
    ref = {
        "ref_id": f"img-ref-{ref_index:03d}",
        "doc_id": document_meta.get("doc_id", ""),
        "path": path,
        "normalized_path": normalized_path,
        "filename": file_path.name,
        "image_id": file_path.stem,
        "alt": alt,
        "caption": caption_info["caption"],
        "caption_position": caption_info["caption_position"],
        "caption_line": caption_info["caption_line"],
        "caption_confidence": caption_info["caption_confidence"],
        "caption_source": caption_info["caption_source"],
        "label_type": label_type,
        "label_number": label_number,
        "section_path": section_path,
        "heading_level": headings[-1][0] if headings else None,
        "markdown_line": line_no,
        "markdown_raw": raw_line.strip(),
        "before_text": nearby_text(lines[: line_no - 1], reverse=True),
        "after_text": nearby_text(lines[line_no:]),
        "nearby_text": "",
        "is_appendix": "附录" in section_path or "原始页面预览" in section_path,
        "is_page_backup": bool(re.match(r"assets/page-\d+", normalized_path)),
        "exists_in_assets": normalized_path in existing_paths,
        "duplicate_index": duplicate_counts[normalized_path],
        "issues": [],
    }
    ref["nearby_text"] = " ".join(filter(None, [ref["before_text"], ref["after_text"]]))
    return ref


def bind_image_caption(alt: str, line_no: int, lines: list[str]) -> dict[str, object]:
    alt_text = str(alt or "").strip()
    if alt_text and not is_weak_image_alt(alt_text):
        return {
            "caption": alt_text,
            "caption_position": "alt",
            "caption_line": line_no,
            "caption_confidence": 0.95,
            "caption_source": "alt",
        }

    before = find_previous_caption_candidate(lines, line_no, alt_text)
    if before:
        return before
    after = find_next_caption_candidate(lines, line_no, alt_text)
    if after:
        return after
    return {
        "caption": alt_text,
        "caption_position": "alt" if alt_text else "none",
        "caption_line": line_no if alt_text else 0,
        "caption_confidence": 0.35 if alt_text else 0.0,
        "caption_source": "alt" if alt_text else "",
    }


def find_previous_caption_candidate(
    lines: list[str], line_no: int, alt: str
) -> dict[str, object] | None:
    checked = 0
    idx = line_no - 2
    while idx >= 0 and checked < 3:
        text = lines[idx].strip()
        idx -= 1
        if not text:
            checked += 1
            continue
        checked += 1
        if is_caption_candidate(text, alt):
            return {
                "caption": text,
                "caption_position": "before",
                "caption_line": idx + 2,
                "caption_confidence": max(0.75, caption_similarity(text, alt)),
                "caption_source": "previous_short_line",
            }
    return None


def find_next_caption_candidate(
    lines: list[str], line_no: int, alt: str
) -> dict[str, object] | None:
    checked = 0
    idx = line_no
    while idx < len(lines) and checked < 2:
        text = lines[idx].strip()
        current_idx = idx
        idx += 1
        if not text:
            checked += 1
            continue
        checked += 1
        if not is_caption_candidate(text, alt):
            continue
        if caption_belongs_to_next_image(lines, current_idx, text, alt):
            continue
        return {
            "caption": text,
            "caption_position": "after",
            "caption_line": current_idx + 1,
            "caption_confidence": max(0.7, caption_similarity(text, alt)),
            "caption_source": "next_short_line",
        }
    return None


def caption_belongs_to_next_image(
    lines: list[str], caption_idx: int, caption: str, current_alt: str
) -> bool:
    for idx in range(caption_idx + 1, min(len(lines), caption_idx + 4)):
        image_matches = list(iter_markdown_image_matches(lines[idx])) + list(
            iter_html_image_matches(lines[idx])
        )
        if not image_matches:
            continue
        next_alt = str(image_matches[0][0] or "")
        if is_weak_image_alt(current_alt):
            return True
        return (
            caption_similarity(caption, next_alt) > caption_similarity(caption, current_alt) + 0.1
        )
    return False


def is_weak_image_alt(text: str) -> bool:
    normalized = normalize_caption_text(text).lower()
    return bool(
        not normalized
        or normalized in {"图", "图片", "image", "figure", "img"}
        or re.match(r"^(图|表)\d+$", normalized)
        or re.match(r"^figure\d+$", normalized)
        or re.match(r"^figure-\d+$", normalized)
    )


def is_caption_candidate(text: str, alt: str) -> bool:
    stripped = text.strip()
    if not stripped or len(stripped) > 80 or stripped.startswith("#") or stripped.startswith("|"):
        return False
    return bool(is_labeled_caption(stripped) or caption_similarity(stripped, alt) >= 0.55)


def is_labeled_caption(text: str) -> bool:
    return bool(re.match(r"^(图|表)\s*\d+([.．:：、\s].+)?$", text.strip()))


def parse_caption_label(text: str) -> tuple[str, str]:
    match = re.match(r"^(图|表)\s*(\d+)", str(text or "").strip())
    if not match:
        return "unknown", ""
    return ("figure" if match.group(1) == "图" else "table", match.group(2))


def caption_similarity(left: str, right: str) -> float:
    left_tokens = caption_tokens(left)
    right_tokens = caption_tokens(right)
    if not left_tokens or not right_tokens:
        return 0.0
    overlap = left_tokens & right_tokens
    return len(overlap) / max(len(left_tokens), len(right_tokens))


def caption_tokens(text: str) -> set[str]:
    normalized = normalize_caption_text(text)
    if not normalized:
        return set()
    tokens = {normalized}
    for size in (2, 3):
        tokens.update(
            normalized[idx : idx + size] for idx in range(max(0, len(normalized) - size + 1))
        )
    return {token for token in tokens if token}


def normalize_caption_text(text: str) -> str:
    text = re.sub(r"^(图|表)\s*\d+([.．:：、\s]*)", "", str(text or "").strip())
    return re.sub(r"[\s,，。.:：;；、\-_/（）()【】\[\]]+", "", text)


def nearby_text(lines: list[str], reverse: bool = False, limit: int = 5) -> str:
    iterable = reversed(lines) if reverse else iter(lines)
    collected = []
    for line in iterable:
        stripped = line.strip()
        if not stripped or stripped.startswith("![") or re.match(r"^\|[-:|\s]+\|$", stripped):
            continue
        collected.append(stripped)
        if len(collected) >= limit:
            break
    if reverse:
        collected.reverse()
    return " ".join(collected)[:800]


def build_kb_fallback_outputs(
    document_meta: dict[str, object],
    readme_markdown: str,
    assets_manifest: list[dict[str, object]],
    image_refs: list[dict[str, object]],
    reason: str,
    image_validation: dict[str, object] | None = None,
) -> dict[str, object]:
    image_validation = image_validation or {}
    references = build_reference_records(
        image_refs, image_validation, default_should_vectorize=False
    )
    images_json = build_images_json(document_meta, assets_manifest, references, reason)
    return {
        "readme_kb_markdown": build_readme_kb_markdown(readme_markdown, references),
        "images_json": images_json,
        "kb_quality_review": build_kb_quality_review(
            assets_manifest, image_refs, references, image_validation, reason
        ),
    }


def build_images_json(
    document_meta: dict[str, object],
    assets_manifest: list[dict[str, object]],
    references: list[dict[str, object]],
    fallback_reason: str = "",
) -> list[dict[str, object]]:
    refs_by_path: dict[str, list[dict[str, object]]] = {}
    for ref in references:
        refs_by_path.setdefault(str(ref.get("path") or ""), []).append(ref)

    images_json = []
    for asset in assets_manifest:
        path = str(asset.get("normalized_path") or asset.get("path") or "")
        asset_refs = refs_by_path.get(path, [])
        image_type = classify_image_type(asset, asset_refs)
        image_should_vectorize = image_type not in {"ignore", "page_backup", "unknown"} and any(
            bool(ref.get("should_vectorize")) for ref in asset_refs
        )
        images_json.append(
            {
                "doc_id": document_meta.get("doc_id", ""),
                "image_id": asset.get("image_id") or Path(path).stem,
                "path": path,
                "filename": asset.get("filename") or Path(path).name,
                "type": image_type,
                "description": first_non_empty(ref.get("description") for ref in asset_refs),
                "ocr_text": "\n".join(unique_texts(ref.get("ocr_text") for ref in asset_refs)),
                "keywords": merge_keywords(asset_refs),
                "should_vectorize": image_should_vectorize,
                "needs_human_review": any(
                    bool(ref.get("needs_human_review")) for ref in asset_refs
                ),
                "confidence": max_confidence(asset_refs),
                "issues": [{"type": "fallback", "message": fallback_reason}]
                if fallback_reason
                else [],
                "references": asset_refs,
            }
        )
    return images_json


def classify_image_type(asset: dict[str, object], references: list[dict[str, object]]) -> str:
    path = str(asset.get("normalized_path") or asset.get("path") or "")
    filename = str(asset.get("filename") or Path(path).name)
    if asset.get("is_page_backup") or re.match(r"page-\d+", Path(path).stem):
        return "page_backup"
    text = " ".join(
        [path, filename]
        + [
            " ".join(
                str(ref.get(key) or "")
                for key in ("alt", "caption", "section_path", "description", "ocr_text")
            )
            for ref in references
        ]
        + [
            " ".join(str(keyword) for keyword in ref.get("keywords", []) or [])
            for ref in references
        ]
    ).lower()
    if any(word in text for word in ["logo", "页眉", "页脚", "装饰", "封面"]):
        return "ignore"
    if any(
        word in text
        for word in [
            "现场照片",
            "工具",
            "设备照片",
            "照片",
            "photo",
            "设备",
            "机器",
            "机械",
            "风管",
            "管道",
            "施工现场",
            "安装成品",
            "吊架",
        ]
    ):
        return "photo"
    if any(word in text for word in ["流程图", "flowchart"]):
        return "flowchart"
    if any(word in text for word in ["示意图", "diagram"]):
        return "diagram"
    if any(word in text for word in ["表格", "table"]):
        return "table"
    if any(word in text for word in ["图表", "chart"]):
        return "chart"
    return "unknown"


def first_non_empty(values: object) -> str:
    for value in values:
        text = str(value or "").strip()
        if text:
            return text
    return ""


def unique_texts(values: object) -> list[str]:
    texts = []
    for value in values:
        text = str(value or "").strip()
        if text and text not in texts:
            texts.append(text)
    return texts


def merge_keywords(references: list[dict[str, object]]) -> list[str]:
    keywords = []
    for ref in references:
        for keyword in ref.get("keywords", []) or []:
            text = str(keyword).strip()
            if text and text not in keywords:
                keywords.append(text)
    return keywords


def max_confidence(references: list[dict[str, object]]) -> float:
    values = []
    for ref in references:
        try:
            values.append(float(ref.get("confidence") or 0))
        except (TypeError, ValueError):
            values.append(0)
    return max(values, default=0)


def build_reference_records(
    image_refs: list[dict[str, object]],
    image_validation: dict[str, object],
    default_should_vectorize: bool,
) -> list[dict[str, object]]:
    suspicious_ref_ids, suspicious_paths = collect_suspicious_ref_keys(image_validation)
    records = []
    for ref in image_refs:
        path = str(ref.get("normalized_path") or ref.get("path") or "")
        issues = normalize_issues(ref.get("issues", []))
        issue_types = {str(issue.get("type") or "") for issue in issues}
        is_suspicious = (
            ref.get("ref_id") in suspicious_ref_ids
            or path in suspicious_paths
            or bool(ref.get("possible_mismatch"))
            or bool(ref.get("needs_human_review"))
            or "possible_mismatch" in issue_types
        )
        ref_type = classify_reference_type(ref)
        is_ignored = (
            bool(ref.get("is_page_backup"))
            or bool(ref.get("is_appendix"))
            or ref_type in {"ignore", "page_backup"}
        )
        if is_suspicious and "possible_mismatch" not in issue_types:
            issues.append({"type": "possible_mismatch", "message": "图片内容与当前章节疑似不匹配"})
        if is_ignored and not issues:
            issues.append(
                {"type": "ignored_image", "message": "附录、页面备份或装饰类图片默认不参与向量化"}
            )
        should_vectorize = (
            bool(default_should_vectorize)
            and not is_suspicious
            and not is_ignored
            and ref_type in {"table", "diagram", "photo", "flowchart", "chart", "mixed"}
        )
        records.append(
            {
                "ref_id": ref.get("ref_id", ""),
                "alt": ref.get("alt", ""),
                "caption": ref.get("caption") or ref.get("alt", ""),
                "section_path": normalized_section_path(ref),
                "markdown_line": ref.get("markdown_line"),
                "description": ref.get("description", ""),
                "image_id": ref.get("image_id") or Path(path).stem,
                "path": path,
                "type": ref_type,
                "should_vectorize": should_vectorize,
                "needs_human_review": bool(is_suspicious),
                "issues": issues,
            }
        )
    return records


def classify_reference_type(ref: dict[str, object]) -> str:
    path = str(ref.get("normalized_path") or ref.get("path") or "")
    if bool(ref.get("is_page_backup")) or re.match(r"assets/page-\d+", path):
        return "page_backup"
    if is_decorative_ref(ref):
        return "ignore"
    text = " ".join(
        [
            str(ref.get(key) or "")
            for key in ("alt", "caption", "section_path", "nearby_text", "description", "ocr_text")
        ]
        + [str(keyword) for keyword in ref.get("keywords", []) or []]
    ).lower()
    if any(
        word in text
        for word in [
            "现场照片",
            "工具",
            "设备照片",
            "照片",
            "photo",
            "设备",
            "机器",
            "机械",
            "风管",
            "管道",
            "施工现场",
            "安装成品",
            "吊架",
        ]
    ):
        return "photo"
    if any(word in text for word in ["流程图", "flowchart"]):
        return "flowchart"
    if any(word in text for word in ["示意图", "diagram"]):
        return "diagram"
    if any(word in text for word in ["表格", "table"]):
        return "table"
    if any(word in text for word in ["图表", "chart"]):
        return "chart"
    return "unknown"


def collect_suspicious_ref_keys(
    image_validation: dict[str, object],
) -> tuple[set[object], set[str]]:
    ref_ids: set[object] = set()
    paths: set[str] = set()
    for item in image_validation.get("suspicious_refs", []) or []:
        if isinstance(item, dict):
            if item.get("ref_id"):
                ref_ids.add(item.get("ref_id"))
            if item.get("path"):
                paths.add(normalize_image_path(str(item.get("path"))))
            if item.get("normalized_path"):
                paths.add(normalize_image_path(str(item.get("normalized_path"))))
    return ref_ids, paths


def normalize_issues(raw_issues: object) -> list[dict[str, object]]:
    if not isinstance(raw_issues, list):
        return []
    normalized = []
    for issue in raw_issues:
        if isinstance(issue, dict):
            normalized.append(issue)
        elif issue:
            normalized.append({"type": "issue", "message": str(issue)})
    return normalized


def is_decorative_ref(ref: dict[str, object]) -> bool:
    text = " ".join(
        str(ref.get(key) or "") for key in ("alt", "caption", "section_path", "nearby_text")
    ).lower()
    return any(word in text for word in ["logo", "页眉", "页脚", "装饰", "封面"])


def normalized_section_path(ref: dict[str, object]) -> str:
    section_path = str(ref.get("section_path") or "").strip()
    if ref.get("is_appendix") and (not section_path or "附录" in section_path):
        return "未映射图片 / 附录"
    return section_path


def build_readme_kb_markdown(readme_markdown: str, references: list[dict[str, object]]) -> str:
    refs_by_line: dict[int, list[dict[str, object]]] = {}
    for ref in references:
        if ref.get("markdown_line"):
            refs_by_line.setdefault(int(ref["markdown_line"]), []).append(ref)
    lines = []
    for idx, line in enumerate(readme_markdown.splitlines(), start=1):
        cleaned_line = strip_image_references(line).rstrip()
        if cleaned_line.strip() or not line.strip():
            lines.append(cleaned_line)
        for ref in refs_by_line.get(idx, []):
            if ref.get("needs_human_review"):
                lines.extend(["", *build_image_exception_block(ref)])
            elif ref.get("should_vectorize"):
                lines.extend(["", *build_image_knowledge_block(ref)])
    return "\n".join(lines).rstrip() + "\n"


def build_image_exception_block(ref: dict[str, object]) -> list[str]:
    issue_text = (
        "；".join(
            str(issue.get("message") or issue.get("type") or "") for issue in ref.get("issues", [])
        )
        or "图片内容与当前章节疑似不匹配"
    )
    return [
        "> **图片引用异常**",
        ">",
        "> 当前图片疑似与所在章节不匹配，暂不参与向量化。",
        ">",
        f"> - 当前章节：{ref.get('section_path') or '未识别'}",
        f"> - 图片路径：{ref.get('path') or ''}",
        f"> - 问题：{issue_text}",
        "> - 处理建议：需人工复核图片引用关系。",
    ]


def build_image_knowledge_block(ref: dict[str, object]) -> list[str]:
    description = str(
        ref.get("description")
        or ref.get("caption")
        or "该图片与当前章节相关，保留原图路径用于知识库回链。"
    )
    block = [
        "> **图片知识库说明**",
        ">",
        f"> - 图片路径：{ref.get('path') or ''}",
        f"> - 所在章节：{ref.get('section_path') or '未识别'}",
        f"> - 图片说明：{description}",
    ]
    if ref.get("ocr_text"):
        block.append(f"> - OCR 文本：{ref.get('ocr_text')}")
    if ref.get("keywords"):
        block.append(f"> - 关键词：{'、'.join(str(item) for item in ref.get('keywords', []))}")
    return block


def build_kb_quality_review(
    assets_manifest: list[dict[str, object]],
    image_refs: list[dict[str, object]],
    references: list[dict[str, object]],
    image_validation: dict[str, object],
    reason: str,
) -> dict[str, object]:
    broken_refs = image_validation.get("broken_refs", []) or []
    needs_human_review = sum(1 for ref in references if ref.get("needs_human_review"))
    unknown_business_refs = [
        ref
        for ref in references
        if ref.get("type") == "unknown"
        and not str(ref.get("section_path", "")).startswith("未映射图片")
    ]
    issues = [{"level": "warning", "type": "fallback", "message": reason}] if reason else []
    issues.extend(
        {
            "level": "warning",
            "type": "needs_human_review",
            "ref_id": ref.get("ref_id"),
            "path": ref.get("path"),
            "message": "图片引用需要人工复核，已禁止向量化。",
        }
        for ref in references
        if ref.get("needs_human_review")
    )
    issues.extend(
        {
            "level": "warning",
            "type": "unknown_business_image",
            "ref_id": ref.get("ref_id"),
            "path": ref.get("path"),
            "message": "业务图片类型仍为 unknown，默认不参与向量化，需补充分类依据或人工复核。",
        }
        for ref in unknown_business_refs
    )
    passed = (
        False
        if reason
        else (
            not broken_refs
            and not unknown_business_refs
            and needs_human_review <= max(3, len(image_refs) // 2 if image_refs else 0)
        )
    )
    score = (
        70
        - (30 if broken_refs else 0)
        - min(30, needs_human_review * 5)
        - min(20, len(unknown_business_refs) * 5)
    )
    return {
        "passed": passed,
        "score": max(0, score),
        "summary": reason,
        "statistics": {
            "total_assets": len(assets_manifest),
            "referenced_images": len(image_refs),
            "unused_images": len(image_validation.get("unused_images", []) or []),
            "vectorized_images": sum(1 for ref in references if ref.get("should_vectorize")),
            "ignored_images": sum(1 for ref in references if not ref.get("should_vectorize")),
            "page_backup_images": sum(
                1 for asset in assets_manifest if asset.get("is_page_backup")
            ),
            "needs_human_review": needs_human_review,
            "unknown_business_images": len(unknown_business_refs),
        },
        "issues": issues,
        "recommendations": ["建议人工复核需要图片语义入库的业务图片。"] if reason else [],
    }


def build_text_chunks(
    document_meta: dict[str, object],
    readme_kb_markdown: str,
    image_references: list[dict[str, object]] | None = None,
) -> list[dict[str, object]]:
    chunks = []
    current_headings: list[tuple[int, str]] = []
    current_lines: list[str] = []
    for line in readme_kb_markdown.splitlines():
        heading_match = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if heading_match:
            if current_headings or current_lines:
                chunks.append(
                    build_chunk(
                        document_meta,
                        len(chunks) + 1,
                        current_headings,
                        current_lines,
                        image_references or [],
                    )
                )
            level = len(heading_match.group(1))
            current_headings = [item for item in current_headings if item[0] < level]
            current_headings.append((level, heading_match.group(2)))
            current_lines = [line]
        else:
            current_lines.append(line)
    if current_headings or current_lines:
        chunks.append(
            build_chunk(
                document_meta,
                len(chunks) + 1,
                current_headings,
                current_lines,
                image_references or [],
            )
        )
    return chunks


def build_chunk(
    document_meta: dict[str, object],
    index: int,
    headings: list[tuple[int, str]],
    lines: list[str],
    image_references: list[dict[str, object]],
) -> dict[str, object]:
    content = "\n".join(lines).strip()
    title = headings[-1][1] if headings else ""
    section_path = " / ".join(title for _, title in headings)
    chunk_image_refs = find_chunk_image_refs(content, image_references)
    return {
        "chunk_id": f"chunk-{index:03d}",
        "doc_id": document_meta.get("doc_id", ""),
        "section_title": title,
        "section_path": section_path,
        "chunk_type": "section_with_images" if chunk_image_refs else "section",
        "content": content,
        "image_refs": chunk_image_refs,
        "source_file": "README.kb.md",
    }


def find_chunk_image_refs(
    content: str, image_references: list[dict[str, object]]
) -> list[dict[str, object]]:
    refs = []
    for ref in image_references:
        path = str(ref.get("path") or "")
        if not path or path not in content:
            continue
        if ref.get("is_page_backup") or ref.get("type") in {"ignore", "page_backup"}:
            continue
        refs.append(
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
    return refs


def write_kb_outputs(
    output_dir: Path,
    intermediate_dir: Path,
    parse_outputs: dict[str, object],
    image_vision_results: list[dict[str, object]],
    kb_outputs: dict[str, object],
    document_meta: dict[str, object],
    image_processing_candidates: list[dict[str, object]] | None = None,
    image_semantic_checks: list[dict[str, object]] | None = None,
    image_decisions: list[dict[str, object]] | None = None,
    image_knowledge_blocks: list[dict[str, object]] | None = None,
    source_image_context_map: list[dict[str, object]] | None = None,
    layout_context_report: dict[str, object] | None = None,
    kb_markdown_name: str = "README.kb.md",
) -> None:
    intermediate_dir.mkdir(parents=True, exist_ok=True)
    (intermediate_dir / "assets_manifest.json").write_text(
        prompt_value_to_text(parse_outputs["assets_manifest"]), encoding="utf-8"
    )
    (intermediate_dir / "image_refs.json").write_text(
        prompt_value_to_text(parse_outputs["image_refs"]), encoding="utf-8"
    )
    (intermediate_dir / "image_validation.json").write_text(
        prompt_value_to_text(parse_outputs["image_validation"]), encoding="utf-8"
    )
    (intermediate_dir / "image_ref_parse_report.json").write_text(
        prompt_value_to_text(parse_outputs["image_ref_parse_report"]), encoding="utf-8"
    )
    (intermediate_dir / "source_image_context_map.json").write_text(
        prompt_value_to_text(source_image_context_map or []), encoding="utf-8"
    )
    (intermediate_dir / "layout_context_report.json").write_text(
        prompt_value_to_text(layout_context_report or {}), encoding="utf-8"
    )
    (intermediate_dir / "image_processing_candidates.json").write_text(
        prompt_value_to_text(image_processing_candidates or []), encoding="utf-8"
    )
    (intermediate_dir / "image_vision_results.json").write_text(
        prompt_value_to_text(image_vision_results), encoding="utf-8"
    )
    (intermediate_dir / "image_semantic_checks.json").write_text(
        prompt_value_to_text(image_semantic_checks or []), encoding="utf-8"
    )
    (intermediate_dir / "image_decisions.json").write_text(
        prompt_value_to_text(image_decisions or []), encoding="utf-8"
    )
    (intermediate_dir / "image_knowledge_blocks.json").write_text(
        prompt_value_to_text(image_knowledge_blocks or []), encoding="utf-8"
    )
    (intermediate_dir / "kb_quality_review.json").write_text(
        prompt_value_to_text(kb_outputs["kb_quality_review"]), encoding="utf-8"
    )
    readme_kb = str(kb_outputs.get("readme_kb_markdown") or "")
    (output_dir / kb_markdown_name).write_text(
        ensure_trailing_newline(readme_kb),
        encoding="utf-8",
    )
    images_json = kb_outputs.get("images_json", [])
    (output_dir / "images.json").write_text(prompt_value_to_text(images_json), encoding="utf-8")
    chunks = kb_outputs.get("chunks_json")
    if chunks is None:
        chunks = build_text_chunks(
            document_meta, readme_kb, image_references=flatten_image_references(images_json)
        )
    (output_dir / "chunks.json").write_text(prompt_value_to_text(chunks), encoding="utf-8")


def flatten_image_references(images_json: object) -> list[dict[str, object]]:
    if not isinstance(images_json, list):
        return []
    refs = []
    for image in images_json:
        if not isinstance(image, dict):
            continue
        for ref in image.get("references", []) or []:
            if isinstance(ref, dict):
                item = dict(ref)
                item.setdefault("image_id", image.get("image_id"))
                item.setdefault("path", image.get("path"))
                item.setdefault("type", image.get("type"))
                refs.append(item)
    return refs


def list_assets_files(assets_dir: Path) -> list[str]:
    if not assets_dir.exists():
        return []
    return [
        f"assets/{path.name}"
        for path in sorted(assets_dir.iterdir())
        if path.is_file()
        and path.suffix.lower()
        in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".svg"}
    ]


def collect_image_metadata(assets_dir: Path) -> list[dict[str, object]]:
    metadata = []
    for relative_path in list_assets_files(assets_dir):
        path = assets_dir.parent / relative_path
        item = {
            "path": relative_path,
            "filename": path.name,
            "extension": path.suffix.lower(),
            "size_bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        try:
            from PIL import Image

            with Image.open(path) as image:
                item["width"] = image.width
                item["height"] = image.height
        except Exception:
            item["width"] = None
            item["height"] = None
        metadata.append(item)
    return metadata


def normalize_image_validation(image_validation: dict[str, object]) -> dict[str, object]:
    if not isinstance(image_validation, dict):
        image_validation = {}
    normalized = {
        "passed": bool(image_validation.get("passed", True)),
        "summary": image_validation.get("summary", ""),
        "broken_refs": image_validation.get("broken_refs", []) or [],
        "unused_images": image_validation.get("unused_images", []) or [],
        "duplicated_refs": image_validation.get("duplicated_refs", []) or [],
        "suspicious_refs": image_validation.get("suspicious_refs", []) or [],
        "empty_alt_refs": image_validation.get("empty_alt_refs", []) or [],
        "path_format_issues": image_validation.get("path_format_issues", []) or [],
        "possible_label_sequence_issues": image_validation.get("possible_label_sequence_issues", [])
        or [],
    }
    normalized["passed"] = not normalized["broken_refs"] and bool(normalized["passed"])
    return normalized


def normalize_image_ref_parse_report(
    report: dict[str, object],
    assets_manifest: list[dict[str, object]],
    image_refs: list[dict[str, object]],
    image_validation: dict[str, object],
) -> dict[str, object]:
    if not isinstance(report, dict):
        report = {}
    referenced = {str(item.get("normalized_path") or item.get("path")) for item in image_refs}
    statistics = dict(report.get("statistics", {}) or {})
    statistics.update(
        {
            "total_assets": len(assets_manifest),
            "total_image_refs": len(image_refs),
            "unique_referenced_images": len(referenced),
            "broken_refs": len(image_validation.get("broken_refs", []) or []),
            "unused_images": len(image_validation.get("unused_images", []) or []),
            "duplicated_refs": len(image_validation.get("duplicated_refs", []) or []),
            "empty_alt_refs": len(image_validation.get("empty_alt_refs", []) or []),
            "suspicious_refs": len(image_validation.get("suspicious_refs", []) or []),
            "page_backup_assets": sum(1 for item in assets_manifest if item.get("is_page_backup")),
            "page_backup_refs": sum(1 for item in image_refs if item.get("is_page_backup")),
        }
    )
    return {
        "passed": bool(report.get("passed", image_validation.get("passed", True))),
        "score": int(report.get("score", 95 if image_validation.get("passed", True) else 60)),
        "summary": report.get("summary", image_validation.get("summary", "")),
        "statistics": statistics,
        "recommendations": report.get("recommendations", []) or [],
    }


def normalize_image_path(path: str) -> str:
    normalized = path.strip().replace("\\", "/")
    if normalized.startswith("./"):
        normalized = normalized[2:]
    return normalized


def ensure_trailing_newline(text: str) -> str:
    return text.rstrip() + "\n"
