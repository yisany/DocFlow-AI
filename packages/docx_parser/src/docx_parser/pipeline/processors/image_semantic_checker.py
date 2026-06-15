from __future__ import annotations

import re

from docx_parser.pipeline.processors.image_candidate_builder import normalize_image_path

KEYWORD_ALIASES = {
    "承插连接": ["承插连接", "承插", "插接"],
    "自攻螺丝": ["自攻螺丝", "自攻螺钉"],
    "拉铆钉": ["拉铆钉", "铆钉"],
    "密封条": ["密封条", "密封"],
    "风管连接": ["风管连接", "螺旋风管", "风管", "连接管", "连接节点"],
    "法兰": ["法兰"],
    "法兰垫料选用": ["法兰垫料选用", "垫料选用"],
    "垫料": ["垫料"],
    "材质": ["材质"],
    "厚度": ["厚度"],
    "吊式支架": ["吊式支架", "支架"],
    "抱箍": ["抱箍", "卡箍"],
    "扁铁": ["扁铁"],
    "风管尺寸": ["风管尺寸", "尺寸"],
    "规格": ["规格"],
    "接水袋": ["接水袋"],
    "漏水": ["漏水"],
    "灌水": ["灌水"],
    "法兰下方": ["法兰下方"],
    "检查": ["检查"],
    "螺栓": ["螺栓"],
    "拧紧": ["拧紧", "拧紧顺序"],
    "编号": ["编号"],
    "空调系统": ["空调系统"],
    "排烟系统": ["排烟系统"],
    "化工系统": ["化工系统"],
    "洗洁精": ["洗洁精", "detergent", "净含量", "产品标签"],
}

CONFLICT_RULES = [
    {
        "name": "接水袋引用与垫料表冲突",
        "expected_any": {"接水袋", "漏水", "灌水", "法兰下方"},
        "actual_any": {"垫料", "材质", "厚度", "空调系统", "排烟系统", "化工系统"},
        "mismatch_type": "image_caption_mismatch",
    },
    {
        "name": "法兰垫料选用表与支架规格表冲突",
        "expected_any": {"法兰垫料选用", "垫料", "材质", "厚度"},
        "actual_any": {"吊式支架", "抱箍", "扁铁", "风管尺寸", "规格"},
        "mismatch_type": "image_caption_mismatch",
    },
    {
        "name": "漏水处理与法兰拧紧顺序冲突",
        "expected_any": {"漏水", "接水袋", "灌水"},
        "actual_any": {"法兰", "螺栓", "拧紧", "编号"},
        "mismatch_type": "image_caption_mismatch",
    },
]


def build_image_semantic_checks(
    image_refs: list[dict[str, object]],
    image_validation: dict[str, object],
    image_vision_results: list[dict[str, object]],
    image_processing_candidates: list[dict[str, object]] | None = None,
) -> list[dict[str, object]]:
    vision_by_path = {
        normalize_image_path(str(item.get("path") or "")): item
        for item in image_vision_results
        if isinstance(item, dict) and item.get("path")
    }
    candidates_by_ref = {
        item.get("ref_id"): item
        for item in image_processing_candidates or []
        if isinstance(item, dict)
    }
    checks = []
    for ref in image_refs:
        path = normalize_image_path(str(ref.get("normalized_path") or ref.get("path") or ""))
        vision = vision_by_path.get(path, {})
        candidate = candidates_by_ref.get(ref.get("ref_id"), {})
        semantic_match = True
        mismatch_type = "none"
        reason = ""
        needs_review = False
        confidence = vision.get("confidence", 0) or 0
        summary = str(vision.get("visual_summary") or "").strip()
        expected = extract_expected_semantics(ref)
        actual = extract_actual_semantics(vision)
        overlap = sorted(set(expected["expected_keywords"]) & set(actual["actual_keywords"]))
        conflicts = find_keyword_conflicts(expected["expected_keywords"], actual["actual_keywords"])

        if bool(ref.get("is_appendix")) and candidate.get("type_hint") != "page_backup":
            semantic_match = False
            mismatch_type = "appendix_unmapped"
            reason = "附录图片未映射回正文业务章节。"
            needs_review = True
        elif not vision:
            semantic_match = False
            mismatch_type = "unknown_content"
            reason = "缺少视觉理解结果，无法确认图片与引用位置是否一致。"
            needs_review = True
        elif conflicts:
            semantic_match = False
            mismatch_type = str(conflicts[0].get("mismatch_type") or "image_caption_mismatch")
            reason = (
                f"{conflicts[0]['name']}：期望语义“{expected['expected_topic']}”，"
                f"实际语义“{actual['actual_topic']}”。"
            )
            needs_review = True
        elif overlap:
            semantic_match = True
            mismatch_type = "none"
            reason = f"引用上下文与视觉内容存在业务关键词重叠：{'、'.join(overlap)}。"
            needs_review = False
        else:
            mismatch = detect_obvious_mismatch(ref, vision)
            if mismatch:
                semantic_match = False
                mismatch_type = mismatch[0]
                reason = mismatch[1]
                needs_review = True
            elif float(confidence or 0) and float(confidence or 0) < 0.5:
                semantic_match = False
                mismatch_type = "low_confidence"
                reason = "视觉理解置信度较低，需人工复核。"
                needs_review = True
            elif actual["actual_type"] == "unknown" or not actual["actual_keywords"]:
                semantic_match = False
                mismatch_type = "unknown_content"
                reason = "视觉内容缺少可用于业务比对的关键词，需人工复核。"
                needs_review = True
            else:
                semantic_match = False
                mismatch_type = "unknown_content"
                reason = (
                    f"引用期望语义“{expected['expected_topic']}”与视觉语义"
                    f"“{actual['actual_topic']}”缺少明确业务重叠。"
                )
                needs_review = True

        checks.append(
            {
                "ref_id": ref.get("ref_id", ""),
                "path": path,
                "section_path": ref.get("section_path", ""),
                "alt": ref.get("alt", ""),
                "caption": ref.get("caption") or ref.get("alt", ""),
                "visual_summary": summary,
                "semantic_match": semantic_match,
                "mismatch_type": mismatch_type,
                "reason": reason,
                "expected_topic": expected["expected_topic"],
                "actual_topic": actual["actual_topic"],
                "expected_keywords": expected["expected_keywords"],
                "expected_source": expected["expected_source"],
                "actual_keywords": actual["actual_keywords"],
                "keyword_overlap": overlap,
                "keyword_conflicts": conflicts,
                "match_basis": build_match_basis(
                    overlap, expected["expected_source"], semantic_match
                ),
                "needs_human_review": needs_review,
                "confidence": confidence,
            }
        )
    return checks


def extract_expected_semantics(ref: dict[str, object]) -> dict[str, object]:
    text, source = select_expected_text(ref)
    keywords = extract_domain_keywords(text)
    if source in {"caption", "alt"} and "连接" in str(text) and "风管连接" not in keywords:
        keywords.append("风管连接")
    return {
        "expected_keywords": keywords,
        "expected_topic": infer_topic(keywords, text, expected=True),
        "expected_type_hint": infer_expected_type(text),
        "expected_source": source,
    }


def select_expected_text(ref: dict[str, object]) -> tuple[str, str]:
    caption = str(ref.get("caption") or "").strip()
    alt = str(ref.get("alt") or "").strip()
    if caption and not is_weak_caption(caption):
        return caption, "caption"
    if alt and not is_weak_caption(alt):
        return alt, "alt"
    local = select_local_context_text(ref)
    if local:
        return local, "local_context"
    related = select_related_nearby_text(ref)
    if related:
        return related, "nearby_text"
    source_context = (
        ref.get("source_context") if isinstance(ref.get("source_context"), dict) else {}
    )
    source_text = " ".join(
        str(source_context.get(key) or "")
        for key in ("nearby_caption", "nearby_raw_text", "source_column_role")
    ).strip()
    if source_text:
        return source_text, "source_layout"
    section = str(ref.get("section_path") or "").strip()
    if section:
        return section, "section"
    return " ".join(value for value in [caption, alt] if value), "none"


def select_local_context_text(ref: dict[str, object]) -> str:
    label_texts = []
    for key in ("before_text", "after_text"):
        label_texts.extend(extract_related_caption_lines(str(ref.get(key) or ""), ref))
    if label_texts:
        return " ".join(label_texts)
    return ""


def select_related_nearby_text(ref: dict[str, object]) -> str:
    return " ".join(extract_related_caption_lines(str(ref.get("nearby_text") or ""), ref))


def extract_related_caption_lines(text: str, ref: dict[str, object]) -> list[str]:
    if not text:
        return []
    label_type = str(ref.get("label_type") or "")
    label_number = str(ref.get("label_number") or "")
    alt = str(ref.get("alt") or "")
    caption = str(ref.get("caption") or "")
    labeled = split_caption_text(text)
    if len(labeled) == 1 and not re.match(r"^(图|表)\s*\d+", labeled[0]):
        return labeled
    if label_type in {"figure", "table"} and label_number:
        prefix = "图" if label_type == "figure" else "表"
        pattern = re.compile(rf"^{prefix}\s*{re.escape(label_number)}([.．:：、\s].*)?$")
        matched = [line for line in labeled if pattern.match(line)]
        if matched:
            return matched[:1]
    related = [
        line
        for line in labeled
        if caption_similarity(line, caption) >= 0.55 or caption_similarity(line, alt) >= 0.55
    ]
    return related[:1]


def split_caption_text(text: str) -> list[str]:
    normalized = re.sub(r"\s+", " ", text.strip())
    matches = list(re.finditer(r"(图|表)\s*\d+([.．:：、\s])", normalized))
    if not matches:
        return [normalized] if normalized else []
    lines = []
    for idx, match in enumerate(matches):
        start = match.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(normalized)
        lines.append(normalized[start:end].strip())
    return [line for line in lines if line]


def is_weak_caption(text: str) -> bool:
    normalized = re.sub(r"[\s\-_.]+", "", str(text or "").strip()).lower()
    return bool(
        not normalized
        or normalized in {"图", "图片", "image", "figure", "img"}
        or re.match(r"^(图|表)\d+$", normalized)
        or re.match(r"^figure\d+$", normalized)
    )


def caption_similarity(left: str, right: str) -> float:
    left_tokens = caption_tokens(left)
    right_tokens = caption_tokens(right)
    if not left_tokens or not right_tokens:
        return 0.0
    return len(left_tokens & right_tokens) / max(len(left_tokens), len(right_tokens))


def caption_tokens(text: str) -> set[str]:
    normalized = re.sub(r"^(图|表)\s*\d+([.．:：、\s]*)", "", str(text or "").strip())
    normalized = re.sub(r"[\s,，。.:：;；、\-_/（）()【】\[\]]+", "", normalized)
    if not normalized:
        return set()
    tokens = {normalized}
    for size in (2, 3):
        tokens.update(
            normalized[idx : idx + size] for idx in range(max(0, len(normalized) - size + 1))
        )
    return {token for token in tokens if token}


def extract_actual_semantics(vision: dict[str, object]) -> dict[str, object]:
    detected = " ".join(
        normalize_detected_object(item) for item in vision.get("detected_objects", []) or []
    )
    text = " ".join(
        [
            str(vision.get("visual_summary") or ""),
            normalize_ocr_text(vision.get("ocr_text")),
            detected,
        ]
    )
    keywords = extract_domain_keywords(text)
    actual_type = str(vision.get("suggested_type") or "unknown").strip().lower() or "unknown"
    return {
        "actual_keywords": keywords,
        "actual_topic": infer_topic(keywords, text, expected=False),
        "actual_type": actual_type,
    }


def normalize_ocr_text(value: object) -> str:
    if isinstance(value, list):
        return " ".join(str(item) for item in value)
    return str(value or "")


def normalize_detected_object(value: object) -> str:
    if isinstance(value, dict):
        for key in ("object", "name", "title"):
            if value.get(key):
                return str(value.get(key))
        return str(value.get("description") or "")
    return str(value or "")


def extract_domain_keywords(text: str) -> list[str]:
    normalized = str(text or "").lower()
    keywords = []
    for canonical, aliases in KEYWORD_ALIASES.items():
        if any(alias.lower() in normalized for alias in aliases):
            keywords.append(canonical)
    return keywords


def infer_expected_type(text: str) -> str:
    stripped = str(text or "")
    if any(word in stripped for word in ["表", "规格表", "参数表", "选用表"]):
        return "table"
    if any(word in stripped for word in ["流程"]):
        return "flowchart"
    if any(word in stripped for word in ["示意", "连接", "节点", "构造"]):
        return "diagram"
    if any(word in stripped for word in ["照片", "接水袋"]):
        return "photo"
    return ""


def infer_topic(keywords: list[str], text: str, expected: bool) -> str:
    keyset = set(keywords)
    if {"承插连接", "风管连接"} & keyset and ("承插连接" in keyset or "承插" in text):
        return "承插连接图"
    if {"吊式支架", "抱箍"} & keyset and {"扁铁", "规格", "风管尺寸"} & keyset:
        return "支架规格表"
    if {"抱箍", "风管连接"} <= keyset:
        return "抱箍式连接图"
    if {"法兰", "螺栓", "拧紧"} <= keyset:
        return "法兰拧紧顺序图"
    if "接水袋" in keyset or {"漏水", "灌水"} & keyset:
        return "接水袋漏水检查"
    if "法兰垫料选用" in keyset or ({"法兰", "垫料"} <= keyset and expected):
        return "法兰垫料选用表"
    if "垫料" in keyset and {"材质", "厚度"} & keyset:
        return "垫料材质及厚度表"
    if "洗洁精" in keyset:
        return "洗洁精产品标签"
    if keywords:
        return " / ".join(keywords[:4])
    return "未知主题"


def find_keyword_conflicts(
    expected_keywords: list[str], actual_keywords: list[str]
) -> list[dict[str, object]]:
    expected = set(expected_keywords)
    actual = set(actual_keywords)
    conflicts = []
    for rule in CONFLICT_RULES:
        if expected & rule["expected_any"] and actual & rule["actual_any"]:
            conflicts.append(
                {
                    "type": rule["mismatch_type"],
                    "name": rule["name"],
                    "expected": sorted(expected & rule["expected_any"]),
                    "actual": sorted(actual & rule["actual_any"]),
                    "mismatch_type": rule["mismatch_type"],
                }
            )
    if "抱箍" in expected and not (actual & {"抱箍", "风管连接"}):
        conflicts.append(
            {
                "type": "image_caption_mismatch",
                "name": "抱箍式连接引用缺少抱箍/连接/风管视觉语义",
                "expected": ["抱箍"],
                "actual": sorted(actual),
                "mismatch_type": "image_caption_mismatch",
            }
        )
    return conflicts


def detect_obvious_mismatch(
    ref: dict[str, object], vision: dict[str, object]
) -> tuple[str, str] | None:
    context = " ".join(
        str(ref.get(key) or "") for key in ("section_path", "alt", "caption", "nearby_text")
    )
    visual = " ".join(
        [str(vision.get("visual_summary") or ""), str(vision.get("ocr_text") or "")]
        + [str(item) for item in vision.get("detected_objects", []) or []]
    )
    context_lower = context.lower()
    visual_lower = visual.lower()
    detergent_words = ["洗洁精", "detergent", "净含量", "产品标签"]
    duct_words = ["风管", "螺旋风管", "连接", "吊架", "支架"]
    if any(word in visual_lower for word in detergent_words) and any(
        word in context_lower for word in duct_words
    ):
        return ("image_section_mismatch", "图片内容为洗洁精标签，与当前风管安装章节不匹配。")
    if (
        "表" in context
        and str(vision.get("suggested_type") or "") not in {"table", "chart"}
        and "表格" not in visual
    ):
        return ("image_caption_mismatch", "图片类型与表号/表格标题不一致。")
    return None


def build_match_basis(overlap: list[str], expected_source: str, semantic_match: bool) -> list[str]:
    basis = []
    if overlap:
        basis.append(
            "vision_vs_caption" if expected_source in {"caption", "alt"} else "vision_vs_section"
        )
    if expected_source == "source_layout":
        basis.append("vision_vs_source_layout")
    if semantic_match and not basis:
        basis.append("vision_vs_section")
    return basis
