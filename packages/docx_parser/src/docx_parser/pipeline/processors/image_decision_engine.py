from __future__ import annotations

from pathlib import Path

from docx_parser.pipeline.processors.image_candidate_builder import (
    collect_validation_keys,
    is_page_backup_path,
    normalize_image_path,
)

VECTOR_TYPES = {"table", "diagram", "photo", "flowchart", "chart", "mixed"}


def build_image_decisions(
    image_refs: list[dict[str, object]],
    image_validation: dict[str, object],
    image_processing_candidates: list[dict[str, object]],
    image_vision_results: list[dict[str, object]],
    image_semantic_checks: list[dict[str, object]],
) -> list[dict[str, object]]:
    broken_ref_ids, broken_paths = collect_validation_keys(
        image_validation.get("broken_refs", []) or []
    )
    suspicious_ref_ids, suspicious_paths = collect_validation_keys(
        image_validation.get("suspicious_refs", []) or []
    )
    candidates_by_ref = {
        item.get("ref_id"): item for item in image_processing_candidates if isinstance(item, dict)
    }
    semantic_by_ref = {
        item.get("ref_id"): item for item in image_semantic_checks if isinstance(item, dict)
    }

    decisions = []
    for ref in image_refs:
        ref_id = ref.get("ref_id", "")
        path = normalize_image_path(str(ref.get("normalized_path") or ref.get("path") or ""))
        candidate = candidates_by_ref.get(ref_id, {})
        semantic = semantic_by_ref.get(ref_id, {})
        final_type = decide_final_type(ref, candidate, {})
        issues = normalize_issues(candidate.get("initial_issues", [])) + normalize_issues(
            ref.get("issues", [])
        )
        needs_review = bool(candidate.get("initial_needs_human_review"))
        block_type = "exception" if needs_review else "none"

        is_broken = (
            ref_id in broken_ref_ids
            or path in broken_paths
            or bool(ref.get("broken_ref"))
            or ref.get("exists_in_assets") is False
        )
        is_suspicious = ref_id in suspicious_ref_ids or path in suspicious_paths
        semantic_match = semantic.get("semantic_match")
        mismatch_type = str(semantic.get("mismatch_type") or "none")

        if is_broken:
            final_type = final_type if final_type != "unknown" else infer_type_from_ref(ref)
            needs_review = True
            block_type = "exception"
            add_issue(issues, "broken_ref", "README.md 引用了该图片，但 assets 中不存在。")
        elif bool(ref.get("is_page_backup")) or is_page_backup_path(path):
            final_type = "page_backup"
            needs_review = False
            block_type = "none"
        elif final_type == "ignore":
            needs_review = False
            block_type = "none"
        elif bool(ref.get("is_appendix")) and semantic.get("mismatch_type") in {
            "appendix_unmapped",
            None,
            "",
        }:
            needs_review = True
            block_type = "exception"
            add_issue(
                issues, "appendix_unmapped", "附录图片未映射回正文业务章节，默认不参与向量化。"
            )
        elif (
            semantic_match is False
            or mismatch_type != "none"
            or semantic.get("needs_human_review") is True
        ):
            needs_review = True
            block_type = "exception"
            add_issue(
                issues,
                str(semantic.get("mismatch_type") or "image_section_mismatch"),
                str(semantic.get("reason") or "图片内容与当前引用位置不匹配。"),
            )
        elif is_suspicious:
            needs_review = True
            block_type = "exception"
            add_issue(
                issues, "suspicious_ref", "图片引用在一致性校验中被标记为可疑，默认不参与向量化。"
            )

        decisions.append(
            {
                "ref_id": ref_id,
                "path": path,
                "final_type": final_type,
                "should_vectorize": False,
                "needs_human_review": bool(needs_review),
                "block_type": block_type,
                "semantic_match": bool(semantic_match) if semantic_match is not None else None,
                "mismatch_type": mismatch_type,
                "issues": issues,
            }
        )
    return decisions


def normalize_type(value: object) -> str:
    text = str(value or "").strip().lower()
    return text if text in VECTOR_TYPES | {"ignore", "page_backup", "unknown"} else "unknown"


def decide_final_type(
    ref: dict[str, object], candidate: dict[str, object], vision: dict[str, object]
) -> str:
    path = normalize_image_path(
        str(ref.get("normalized_path") or ref.get("path") or candidate.get("path") or "")
    )
    if bool(ref.get("is_page_backup")) or is_page_backup_path(path):
        return "page_backup"
    vision_type = normalize_type(vision.get("suggested_type"))
    evidence_type = infer_type_from_vision(vision)
    candidate_type = normalize_type(candidate.get("type_hint"))
    if vision_type == "ignore" and evidence_type == "unknown" and has_ignore_evidence(vision, ref):
        return "ignore"
    if evidence_type in VECTOR_TYPES:
        return evidence_type
    if vision_type in VECTOR_TYPES:
        return vision_type
    if candidate_type == "ignore" and has_ignore_evidence(vision, ref):
        return "ignore"
    if candidate_type in VECTOR_TYPES:
        return candidate_type
    return infer_type_from_ref(ref)


def infer_type_from_vision(vision: dict[str, object]) -> str:
    text = vision_text(vision)
    if any(
        word in text
        for word in ["表格", "表", "材料", "规格", "厚度", "尺寸", "参数", "选用", "扁铁", "抱箍"]
    ):
        return "table"
    if any(
        word in text for word in ["示意图", "结构图", "连接图", "安装图", "节点", "剖面", "示意"]
    ):
        return "diagram"
    if any(word in text for word in ["现场", "实拍", "工具", "设备", "施工", "照片", "接水袋"]):
        return "photo"
    if any(word in text for word in ["流程", "箭头"]):
        return "flowchart"
    return "unknown"


def has_ignore_evidence(vision: dict[str, object], ref: dict[str, object]) -> bool:
    text = " ".join(
        [vision_text(vision), str(ref.get("alt") or ""), str(ref.get("caption") or "")]
    ).lower()
    ignore_words = [
        "logo",
        "页眉",
        "页脚",
        "装饰",
        "背景图",
        "小图标",
        "水印",
        "header",
        "footer",
        "decorative",
        "watermark",
    ]
    business_words = [
        "表",
        "规格",
        "材料",
        "参数",
        "工具",
        "设备",
        "施工",
        "现场",
        "示意",
        "结构",
        "安装",
        "流程",
        "检查",
        "风管",
        "抱箍",
        "扁铁",
    ]
    return any(word in text for word in ignore_words) and not any(
        word in text for word in business_words
    )


def vision_text(vision: dict[str, object]) -> str:
    detected = []
    for item in vision.get("detected_objects", []) or []:
        if isinstance(item, dict):
            detected.append(
                str(
                    item.get("object")
                    or item.get("name")
                    or item.get("title")
                    or item.get("description")
                    or ""
                )
            )
        else:
            detected.append(str(item))
    return " ".join(
        [str(vision.get("visual_summary") or ""), str(vision.get("ocr_text") or ""), *detected]
    ).lower()


def has_valid_table_ocr(vision: dict[str, object]) -> bool:
    ocr_text = str(vision.get("ocr_text") or "").strip()
    try:
        confidence = float(vision.get("ocr_confidence") or vision.get("confidence") or 0)
    except (TypeError, ValueError):
        confidence = 0
    return bool(ocr_text and (confidence == 0 or confidence >= 0.3))


def infer_type_from_ref(ref: dict[str, object]) -> str:
    path = normalize_image_path(str(ref.get("normalized_path") or ref.get("path") or ""))
    text = " ".join(
        str(ref.get(key) or "") for key in ("alt", "caption", "section_path", "nearby_text")
    ).lower()
    if is_page_backup_path(path):
        return "page_backup"
    if any(
        word in text or word in path.lower()
        for word in ["logo", "页眉", "页脚", "header", "footer", "装饰"]
    ):
        return "ignore"
    if any(word in text for word in ["表", "table", "规格", "参数"]):
        return "table"
    if any(word in text for word in ["流程", "flowchart"]):
        return "flowchart"
    if any(word in text for word in ["示意", "连接图", "构造", "diagram"]):
        return "diagram"
    if any(word in text for word in ["照片", "photo", "现场", "设备", "工具", "风管"]):
        return "photo"
    if Path(path).stem.startswith("figure-"):
        return "unknown"
    return "unknown"


def normalize_issues(raw_issues: object) -> list[dict[str, object]]:
    if not isinstance(raw_issues, list):
        return []
    issues = []
    for issue in raw_issues:
        if isinstance(issue, dict):
            issues.append(
                {
                    "type": str(issue.get("type") or "issue"),
                    "message": str(
                        issue.get("message") or issue.get("reason") or issue.get("type") or ""
                    ),
                }
            )
        elif issue:
            issues.append({"type": "issue", "message": str(issue)})
    return issues


def add_issue(issues: list[dict[str, object]], issue_type: str, message: str) -> None:
    if not any(
        item.get("type") == issue_type and item.get("message") == message for item in issues
    ):
        issues.append({"type": issue_type, "message": message})
