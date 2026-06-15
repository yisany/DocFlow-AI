from __future__ import annotations

from docx_parser.pipeline.processors.markdown_structure import (
    find_missing_parent_overviews,
    find_weak_parent_overviews,
    has_effective_parent_overview,
)


def build_kb_quality_review_v2(
    readme_kb_markdown: str,
    images_json: list[dict[str, object]],
    chunks_json: list[dict[str, object]],
    image_validation: dict[str, object],
    image_decisions: list[dict[str, object]],
    assets_manifest: list[dict[str, object]] | None = None,
    vision_unavailable: bool = False,
) -> dict[str, object]:
    issues: list[dict[str, object]] = []
    broken_refs = image_validation.get("broken_refs", []) or []
    for item in broken_refs:
        issues.append(
            issue(
                "error",
                "broken_ref",
                item.get("ref_id") if isinstance(item, dict) else "",
                item.get("path") if isinstance(item, dict) else "",
                "存在缺失图片引用。",
            )
        )

    refs = flatten_image_references(images_json)
    for ref in refs:
        if ref.get("should_vectorize") and ref.get("needs_human_review"):
            issues.append(
                issue(
                    "error",
                    "vectorize_with_human_review",
                    ref.get("ref_id"),
                    ref.get("path"),
                    "引用仍需人工复核但被标记为向量化。",
                )
            )
        if ref.get("should_vectorize") and not str(ref.get("description") or "").strip():
            issues.append(
                issue(
                    "error",
                    "empty_description",
                    ref.get("ref_id"),
                    ref.get("path"),
                    "向量化图片引用缺少 description。",
                )
            )
    for image in images_json:
        image_type = image.get("final_type") or image.get("type")
        if image.get("should_vectorize") and image_type in {"unknown", "page_backup", "ignore"}:
            issues.append(
                issue(
                    "error",
                    "invalid_vectorized_type",
                    "",
                    image.get("path"),
                    f"{image_type} 类型不允许向量化。",
                )
            )
        if image_type == "table" and image.get("should_vectorize") and not image_has_ocr(image):
            issues.append(
                issue(
                    "error",
                    "missing_ocr_for_table",
                    "",
                    image.get("path"),
                    "表格截图缺少有效 OCR 却被标记为向量化。",
                )
            )

    for decision in image_decisions:
        if decision.get("should_vectorize") and decision.get("needs_human_review"):
            issues.append(
                issue(
                    "error",
                    "decision_vectorize_with_human_review",
                    decision.get("ref_id"),
                    decision.get("path"),
                    "裁决结果中需人工复核的图片仍被向量化。",
                )
            )
        if decision.get("semantic_match") is False and decision.get("should_vectorize"):
            issues.append(
                issue(
                    "error",
                    "semantic_mismatch_vectorized",
                    decision.get("ref_id"),
                    decision.get("path"),
                    "语义不匹配图片仍被向量化。",
                )
            )
        if decision.get("final_type") in {"page_backup", "ignore"} and decision.get(
            "should_vectorize"
        ):
            issues.append(
                issue(
                    "error",
                    "ignored_type_vectorized",
                    decision.get("ref_id"),
                    decision.get("path"),
                    "page_backup/ignore 类型不允许向量化。",
                )
            )
        if (
            decision.get("final_type") == "table"
            and decision.get("should_vectorize")
            and decision_has_issue(decision, "missing_ocr_for_table")
        ):
            issues.append(
                issue(
                    "error",
                    "missing_ocr_for_table",
                    decision.get("ref_id"),
                    decision.get("path"),
                    "表格截图缺少有效 OCR 却被标记为向量化。",
                )
            )
        if decision.get("semantic_match") is False and decision.get("block_type") == "knowledge":
            issues.append(
                issue(
                    "error",
                    "semantic_mismatch_vectorized",
                    decision.get("ref_id"),
                    decision.get("path"),
                    "语义不匹配引用生成了知识库说明块。",
                )
            )

    if "> **图片知识库说明**" in readme_kb_markdown:
        for decision in image_decisions:
            if (
                decision.get("semantic_match") is False
                and decision.get("path") in readme_kb_markdown
            ):
                # 异常块允许出现；只阻止同一异常引用被裁决为 knowledge。
                if decision.get("block_type") == "knowledge":
                    issues.append(
                        issue(
                            "error",
                            "mismatch_has_knowledge_block",
                            decision.get("ref_id"),
                            decision.get("path"),
                            "错配图片不应生成完整知识库说明。",
                        )
                    )

    missing_parent_overviews = find_missing_parent_overviews(readme_kb_markdown)
    weak_parent_overviews = find_weak_parent_overviews(readme_kb_markdown)
    for item in missing_parent_overviews:
        issues.append(
            {
                "level": "warning",
                "type": "missing_parent_section_overview",
                "section_path": item.get("section_path", ""),
                "message": (
                    "README.kb.md 中该非叶子标题缺少父级章节概览，"
                    "可能导致知识库分段时产生弱语义 chunk。"
                ),
            }
        )
    for item in weak_parent_overviews:
        issues.append(
            {
                "level": "warning",
                "type": "weak_parent_section_overview",
                "section_path": item.get("section_path", ""),
                "message": "README.kb.md 中该父级章节概览过于空泛，检索价值较低。",
            }
        )

    image_ref_ids = {ref.get("ref_id") for ref in refs}
    for chunk in chunks_json:
        if chunk.get("chunk_type") == "section_overview":
            validate_section_overview_chunk(chunk, issues)
        for chunk_ref in chunk.get("image_refs", []) or []:
            if chunk_ref.get("ref_id") not in image_ref_ids:
                issues.append(
                    issue(
                        "error",
                        "chunk_ref_without_image_reference",
                        chunk_ref.get("ref_id"),
                        chunk_ref.get("path"),
                        "chunks.json.image_refs 无法回链到 images.json.references。",
                    )
                )

    for decision in image_decisions:
        if decision.get("needs_human_review") and not decision.get("should_vectorize"):
            issues.append(
                issue(
                    "warning",
                    first_issue_type(decision),
                    decision.get("ref_id"),
                    decision.get("path"),
                    first_issue_message(decision) or "图片引用已排除向量化并标记人工复核。",
                )
            )

    vectorized = sum(1 for ref in refs if ref.get("should_vectorize"))
    needs_review = sum(1 for ref in refs if ref.get("needs_human_review"))
    total_refs = len(refs)
    page_backup = count_assets_by_type(assets_manifest, images_json, "page_backup")
    ignored = count_assets_by_type(assets_manifest, images_json, "ignore")
    table_images = sum(
        1 for item in images_json if (item.get("final_type") or item.get("type")) == "table"
    )
    table_ocr_chunks = sum(1 for item in chunks_json if item.get("chunk_type") == "table_ocr")
    section_overview_chunks = sum(
        1 for item in chunks_json if item.get("chunk_type") == "section_overview"
    )
    error_count = sum(1 for item in issues if item["level"] == "error")
    warning_count = sum(1 for item in issues if item["level"] == "warning")
    score = max(0, 100 - error_count * 20 - warning_count * 5)
    manual_review_required = bool(total_refs and needs_review / total_refs >= 0.3)
    if manual_review_required:
        issues.append(
            issue(
                "error",
                "manual_review_ratio_high",
                "",
                "",
                "需要人工复核的图片引用比例达到或超过 30%。",
            )
        )
        error_count += 1
        score = max(0, score - 20)
    if score < 70:
        issues.append(
            issue("error", "score_below_threshold", "", "", "质量评分低于 70，不允许通过。")
        )
        error_count += 1
    passed = error_count == 0 and score >= 70 and not manual_review_required
    summary = build_summary(error_count, warning_count, needs_review, vision_unavailable)
    return {
        "passed": passed,
        "score": score,
        "summary": summary,
        "manual_review_required": manual_review_required,
        "statistics": {
            "total_assets": len(assets_manifest or images_json),
            "total_image_refs": total_refs,
            "vectorized_refs": vectorized,
            "needs_human_review_refs": needs_review,
            "page_backup_images": page_backup,
            "ignored_images": ignored,
            "table_images": table_images,
            "table_ocr_chunks": table_ocr_chunks,
            "section_overview_chunks": section_overview_chunks,
            "missing_parent_overviews": len(missing_parent_overviews),
            "weak_parent_overviews": len(weak_parent_overviews),
            "unsupported_parent_overviews": 0,
        },
        "issues": issues,
        "recommendations": build_recommendations(issues),
    }


def flatten_image_references(images_json: list[dict[str, object]]) -> list[dict[str, object]]:
    refs = []
    for image in images_json:
        for ref in image.get("references", []) or []:
            if isinstance(ref, dict):
                item = dict(ref)
                item.setdefault("path", image.get("path"))
                refs.append(item)
    return refs


def image_has_ocr(image: dict[str, object]) -> bool:
    if str(image.get("ocr_text") or "").strip():
        return True
    for ref in image.get("references", []) or []:
        if isinstance(ref, dict) and str(ref.get("ocr_text") or "").strip():
            return True
    return False


def decision_has_issue(decision: dict[str, object], issue_type: str) -> bool:
    return any(
        isinstance(item, dict) and item.get("type") == issue_type
        for item in decision.get("issues", []) or []
    )


def validate_section_overview_chunk(
    chunk: dict[str, object], issues: list[dict[str, object]]
) -> None:
    content = str(chunk.get("content") or "").strip()
    title = str(chunk.get("section_title") or "").strip()
    if not content:
        issues.append(
            issue(
                "error",
                "empty_section_overview_chunk",
                chunk.get("chunk_id"),
                "",
                "chunks.json 中存在空的 section_overview chunk。",
            )
        )
    elif content == title:
        issues.append(
            issue(
                "error",
                "empty_section_overview_chunk",
                chunk.get("chunk_id"),
                "",
                "section_overview chunk 内容不能等于标题。",
            )
        )
    elif not has_effective_parent_overview(content):
        issues.append(
            issue(
                "warning",
                "weak_section_overview_chunk",
                chunk.get("chunk_id"),
                "",
                "section_overview chunk 内容过于空泛，检索价值较低。",
            )
        )
    for ref in chunk.get("image_refs", []) or []:
        if (
            isinstance(ref, dict)
            and ref.get("should_vectorize") is False
            and str(ref.get("path") or "").split("/")[-1].startswith("page-")
        ):
            issues.append(
                issue(
                    "error",
                    "section_overview_has_page_backup",
                    chunk.get("chunk_id"),
                    ref.get("path"),
                    "section_overview chunk 不应携带 page_backup 图片。",
                )
            )


def issue(
    level: str, issue_type: str, ref_id: object, path: object, message: str
) -> dict[str, object]:
    return {
        "level": level,
        "type": issue_type,
        "ref_id": ref_id or "",
        "path": path or "",
        "message": message,
    }


def first_issue_type(decision: dict[str, object]) -> str:
    for item in decision.get("issues", []) or []:
        if isinstance(item, dict) and item.get("type"):
            return str(item.get("type"))
    return "needs_human_review"


def first_issue_message(decision: dict[str, object]) -> str:
    for item in decision.get("issues", []) or []:
        if isinstance(item, dict) and item.get("message"):
            return str(item.get("message"))
    return ""


def build_summary(
    error_count: int, warning_count: int, needs_review: int, vision_unavailable: bool
) -> str:
    if vision_unavailable:
        return "视觉理解不可用，已按保守策略生成知识库产物并标记需复核项。"
    if error_count:
        return f"发现 {error_count} 个严重结构化问题，知识库增强未通过。"
    if needs_review:
        return f"发现 {needs_review} 个图片引用需要人工复核，均已排除向量化。"
    if warning_count:
        return f"知识库增强通过，存在 {warning_count} 个警告项。"
    return "知识库增强通过，未发现严重结构化问题。"


def build_recommendations(issues: list[dict[str, object]]) -> list[str]:
    review_ids = [
        str(item.get("ref_id"))
        for item in issues
        if item.get("level") == "warning" and item.get("ref_id")
    ]
    if review_ids:
        return [f"建议人工复核 {'、'.join(review_ids)} 的图片引用关系。"]
    return []


def count_assets_by_type(
    assets_manifest: list[dict[str, object]] | None,
    images_json: list[dict[str, object]],
    image_type: str,
) -> int:
    if image_type == "page_backup" and assets_manifest:
        return sum(
            1
            for item in assets_manifest
            if item.get("is_page_backup")
            or str(item.get("path") or "").split("/")[-1].startswith("page-")
        )
    if image_type == "ignore" and assets_manifest:
        return sum(
            1
            for item in assets_manifest
            if any(
                word in str(item.get("path") or "").lower()
                for word in ["logo", "header", "footer", "decorative"]
            )
        )
    return sum(
        1 for item in images_json if (item.get("final_type") or item.get("type")) == image_type
    )
