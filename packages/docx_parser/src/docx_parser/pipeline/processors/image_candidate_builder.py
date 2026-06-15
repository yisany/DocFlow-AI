from __future__ import annotations

import re


def build_image_processing_candidates(
    assets_manifest: list[dict[str, object]],
    image_refs: list[dict[str, object]],
    image_validation: dict[str, object],
) -> list[dict[str, object]]:
    suspicious_ref_ids, suspicious_paths = collect_validation_keys(
        image_validation.get("suspicious_refs", []) or []
    )
    candidates = []
    for ref in image_refs:
        path = normalize_image_path(str(ref.get("normalized_path") or ref.get("path") or ""))
        is_page_backup = bool(ref.get("is_page_backup")) or is_page_backup_path(path)
        is_appendix = bool(ref.get("is_appendix")) or is_appendix_section(
            str(ref.get("section_path") or "")
        )
        is_suspicious = ref.get("ref_id") in suspicious_ref_ids or path in suspicious_paths
        type_hint = ""
        should_process = True
        initial_review = False
        initial_issues: list[dict[str, object]] = []

        if is_page_backup:
            type_hint = "page_backup"
            should_process = False
        elif is_decorative_ref(ref):
            type_hint = "ignore"
            should_process = False
        elif is_appendix:
            initial_review = True
            initial_issues.append(
                {
                    "type": "appendix_unmapped",
                    "message": "附录图片默认视为未映射业务引用，需后续裁决确认。",
                }
            )

        if is_suspicious:
            should_process = True
            initial_review = True
            initial_issues.append(
                {
                    "type": "suspicious_ref",
                    "message": "图片引用已在一致性校验中标记为可疑。",
                }
            )

        candidates.append(
            {
                "ref_id": ref.get("ref_id", ""),
                "path": path,
                "section_path": ref.get("section_path", ""),
                "is_appendix": is_appendix,
                "is_page_backup": is_page_backup,
                "should_process_vision": should_process,
                "type_hint": type_hint,
                "initial_needs_human_review": initial_review,
                "initial_issues": initial_issues,
            }
        )
    return candidates


def collect_validation_keys(items: list[object]) -> tuple[set[object], set[str]]:
    ref_ids: set[object] = set()
    paths: set[str] = set()
    for item in items:
        if not isinstance(item, dict):
            continue
        if item.get("ref_id"):
            ref_ids.add(item.get("ref_id"))
        for key in ("path", "normalized_path"):
            if item.get(key):
                paths.add(normalize_image_path(str(item.get(key))))
    return ref_ids, paths


def normalize_image_path(path: str) -> str:
    normalized = path.strip().replace("\\", "/")
    if normalized.startswith("./"):
        normalized = normalized[2:]
    return normalized


def is_page_backup_path(path: str) -> bool:
    return bool(re.match(r"assets/page-\d+", path) or re.match(r"page-\d+", path))


def is_appendix_section(section_path: str) -> bool:
    return any(word in section_path for word in ["附录", "原始页面预览", "提取图片"])


def is_decorative_ref(ref: dict[str, object]) -> bool:
    text = " ".join(
        str(ref.get(key) or "") for key in ("path", "alt", "caption", "section_path", "nearby_text")
    ).lower()
    return any(
        word in text
        for word in ["logo", "页眉", "页脚", "header", "footer", "decorative", "装饰", "封面"]
    )
