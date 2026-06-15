from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
MARKDOWN_IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]+\)")
HTML_IMG_RE = re.compile(r"<\s*img\b[^>]*>", re.IGNORECASE)
PARAMETER_RE = re.compile(r"\d+(?:\.\d+)?\s*(?:mm|cm|m|kg|g|MPa|Pa|%|‰|度|℃|°C)?", re.IGNORECASE)
PLACEHOLDER_TEXTS = {
    "无",
    "暂无",
    "无内容",
    "待补充",
    "待完善",
    "不适用",
    "n/a",
    "na",
    "-",
}
IMAGE_ONLY_TEXTS = (
    "见图",
    "见下图",
    "如下图",
    "如图",
    "详见照片",
    "见照片",
    "详见图片",
    "如下照片",
)
IMAGE_RESIDUAL_PHRASES = (
    "详见照片",
    "见照片",
    "详见图片",
    "见图片",
    "如下图所示",
    "如上图所示",
    "如图所示",
    "如下图",
    "如上图",
    "见下图",
    "见上图",
    "见图",
    "下图",
    "上图",
    "图片如下",
    "照片如下",
    "如下表",
    "详见表格截图",
)
NUMBERED_IMAGE_REF_RE = re.compile(r"(?:详见|参见|见)?\s*(图|表)\s*([0-9一二三四五六七八九十]+)")
CLAUSE_SPLIT_RE = re.compile(r"([，,；;。.!！？?])")
CONFIRMATION_TEXT = (
    "原文提到图片，但当前知识库版本未保留图片；具体样式需结合原始文件或现场标准确认。"
)


@dataclass(frozen=True)
class MarkdownSection:
    level: int
    title: str
    path: list[str]
    line_no: int
    start_index: int
    end_index: int
    direct_content_lines: list[str]
    child_count: int


@dataclass(frozen=True)
class RagflowCleanupResult:
    markdown: str
    report: dict[str, Any]


def cleanup_empty_sections(
    markdown: str,
    output_path: Path | str | None = None,
    report_path: Path | str | None = None,
) -> RagflowCleanupResult:
    sections = parse_markdown_sections(markdown)
    removed_sections: list[dict[str, Any]] = []
    kept_empty_like_sections: list[dict[str, Any]] = []
    warnings: list[str] = []
    remove_line_indexes: set[int] = set()

    for section in sections:
        classification = classify_empty_section(section)
        if classification == "effective":
            continue
        if classification == "parent_without_direct_content":
            kept_empty_like_sections.append(
                build_section_record(section, "parent_without_direct_content")
            )
            warnings.append(f"kept_parent_without_direct_content:{' / '.join(section.path)}")
            continue
        if classification == "review_required":
            kept_empty_like_sections.append(build_section_record(section, "review_required"))
            warnings.append(f"kept_empty_like_section:{' / '.join(section.path)}")
            continue

        removed_sections.append(build_section_record(section, classification))
        remove_line_indexes.update(range(section.start_index, section.end_index))

    cleaned_lines = [
        line.rstrip()
        for idx, line in enumerate(markdown.splitlines())
        if idx not in remove_line_indexes
    ]
    empty_cleaned_markdown = "\n".join(cleaned_lines).rstrip() + "\n"
    cleaned_markdown, image_residuals, rewrites, image_warnings = (
        rewrite_image_residual_expressions(empty_cleaned_markdown)
    )
    warnings.extend(image_warnings)
    report = build_cleanup_report(
        removed_sections=removed_sections,
        kept_empty_like_sections=kept_empty_like_sections,
        warnings=warnings,
        image_residuals=image_residuals,
        rewrites=rewrites,
    )
    write_text_if_requested(output_path, cleaned_markdown)
    write_json_if_requested(report_path, report)
    return RagflowCleanupResult(markdown=cleaned_markdown, report=report)


def cleanup_empty_sections_from_file(
    input_path: Path | str,
    output_path: Path | str | None = None,
    report_path: Path | str | None = None,
) -> RagflowCleanupResult:
    source_path = Path(input_path)
    if not source_path.exists():
        report = build_cleanup_report(
            removed_sections=[],
            kept_empty_like_sections=[],
            warnings=[f"input_missing:{source_path}"],
            input_exists=False,
        )
        write_json_if_requested(report_path, report)
        return RagflowCleanupResult(markdown="", report=report)
    return cleanup_empty_sections(
        markdown=source_path.read_text(encoding="utf-8"),
        output_path=output_path,
        report_path=report_path,
    )


def rewrite_image_residual_expressions(
    markdown: str,
) -> tuple[str, list[dict[str, Any]], list[dict[str, Any]], list[str]]:
    output_lines: list[str] = []
    image_residuals: list[dict[str, Any]] = []
    rewrites: list[dict[str, Any]] = []
    warnings: list[str] = []

    for line_no, line in enumerate(markdown.splitlines(), start=1):
        rewritten, records = rewrite_image_residual_line(line, line_no)
        output_lines.append(rewritten)
        for record in records:
            image_residuals.append(record)
            if record["rewritten_text"] != record["original_text"]:
                rewrites.append(record)
            if record.get("needs_human_review"):
                warnings.append(f"image_residual_needs_review:{line_no}")

    return "\n".join(output_lines).rstrip() + "\n", image_residuals, rewrites, warnings


def rewrite_image_residual_line(line: str, line_no: int) -> tuple[str, list[dict[str, Any]]]:
    if not contains_image_residual(line):
        return line.rstrip(), []
    if HEADING_RE.match(line.strip()):
        return line.rstrip(), []

    original = line.rstrip()
    numbered_match = NUMBERED_IMAGE_REF_RE.search(original)
    if numbered_match:
        rewritten = rewrite_numbered_image_reference(original, numbered_match)
        return rewritten, [
            build_rewrite_record(
                line_no=line_no,
                original_text=original,
                rewritten_text=rewritten,
                rule_name="numbered_image_reference",
                needs_human_review=True,
            )
        ]

    rewritten = rewrite_non_numbered_image_reference(original)
    return rewritten, [
        build_rewrite_record(
            line_no=line_no,
            original_text=original,
            rewritten_text=rewritten,
            rule_name="image_dependency_phrase",
            needs_human_review=False,
        )
    ]


def contains_image_residual(text: str) -> bool:
    return any(phrase in text for phrase in IMAGE_RESIDUAL_PHRASES) or bool(
        NUMBERED_IMAGE_REF_RE.search(text)
    )


def rewrite_numbered_image_reference(text: str, match: re.Match[str]) -> str:
    label = f"{match.group(1)}{match.group(2)}"
    prefix = text[: match.start()].strip(" ，,；;。.!！？?")
    if prefix:
        return f"{prefix}需结合原始文件中的{label}确认。"
    return f"原文引用{label}，当前知识库版本未保留图片；具体内容需结合原始文件确认。"


def rewrite_non_numbered_image_reference(text: str) -> str:
    tokens = CLAUSE_SPLIT_RE.split(text)
    clauses: list[str] = []
    pending_punctuation = ""
    confirmation_needed = False
    for index in range(0, len(tokens), 2):
        clause = tokens[index].strip()
        punctuation = tokens[index + 1] if index + 1 < len(tokens) else ""
        if not clause:
            pending_punctuation = punctuation
            continue
        if contains_image_residual(clause):
            cleaned_clause, needs_confirmation = remove_image_dependency_from_clause(clause)
            confirmation_needed = confirmation_needed or needs_confirmation
            if cleaned_clause:
                clauses.append(cleaned_clause + normalize_sentence_punctuation(punctuation))
            continue
        clauses.append(clause + normalize_sentence_punctuation(punctuation or pending_punctuation))
        pending_punctuation = ""

    rewritten = "".join(clauses).strip()
    if confirmation_needed:
        rewritten = rewritten.rstrip("，,；;")
        if rewritten and not rewritten.endswith(("。", "！", "？", ".", "!", "?")):
            rewritten += "。"
        rewritten = f"{rewritten}{build_confirmation_sentence(text)}"
    if not rewritten:
        rewritten = CONFIRMATION_TEXT
    return rewritten


def remove_image_dependency_from_clause(clause: str) -> tuple[str, bool]:
    cleaned = clause
    for phrase in sorted(IMAGE_RESIDUAL_PHRASES, key=len, reverse=True):
        cleaned = cleaned.replace(phrase, "")
    cleaned = cleaned.replace("所示", "")
    cleaned = cleaned.strip(" ，,；;。.!！？?")
    if not cleaned or is_weak_image_leftover(cleaned):
        return "", True
    return cleaned, True


def is_weak_image_leftover(text: str) -> bool:
    weak_words = ("样式", "方式", "做法", "节点", "如下", "如下所示", "照片", "图片")
    return len(text) <= 8 and any(word in text for word in weak_words)


def build_confirmation_sentence(original_text: str) -> str:
    if "方式" in original_text:
        return "具体方式需结合原始文件或现场标准确认。"
    if "节点" in original_text:
        return "具体节点做法需结合原始文件或现场标准确认。"
    if "样式" in original_text:
        return "具体样式需结合原始文件或现场标准确认。"
    return CONFIRMATION_TEXT


def normalize_sentence_punctuation(punctuation: str) -> str:
    if punctuation in {",", "，", ";", "；"}:
        return "，"
    return punctuation


def build_rewrite_record(
    line_no: int,
    original_text: str,
    rewritten_text: str,
    rule_name: str,
    needs_human_review: bool,
) -> dict[str, Any]:
    return {
        "line_no": line_no,
        "original_text": original_text,
        "rewritten_text": rewritten_text,
        "rule_name": rule_name,
        "needs_human_review": needs_human_review,
    }


def parse_markdown_sections(markdown: str) -> list[MarkdownSection]:
    lines = markdown.splitlines()
    raw_headings: list[dict[str, Any]] = []
    stack: list[tuple[int, str]] = []
    for index, line in enumerate(lines):
        match = HEADING_RE.match(line.strip())
        if not match:
            continue
        level = len(match.group(1))
        title = match.group(2).strip()
        stack = [item for item in stack if item[0] < level]
        stack.append((level, title))
        raw_headings.append(
            {
                "level": level,
                "title": title,
                "line_no": index + 1,
                "start_index": index,
                "path": [item[1] for item in stack],
            }
        )

    sections: list[MarkdownSection] = []
    for pos, heading in enumerate(raw_headings):
        level = int(heading["level"])
        start_index = int(heading["start_index"])
        end_index = len(lines)
        direct_end_index = len(lines)
        child_count = 0
        for later in raw_headings[pos + 1 :]:
            later_level = int(later["level"])
            later_start = int(later["start_index"])
            if later_level <= level:
                end_index = later_start
                direct_end_index = min(direct_end_index, later_start)
                break
            child_count += 1
            direct_end_index = min(direct_end_index, later_start)
        direct_content_lines = lines[start_index + 1 : direct_end_index]
        sections.append(
            MarkdownSection(
                level=level,
                title=str(heading["title"]),
                path=list(heading["path"]),
                line_no=int(heading["line_no"]),
                start_index=start_index,
                end_index=end_index,
                direct_content_lines=direct_content_lines,
                child_count=child_count,
            )
        )
    return sections


def classify_empty_section(section: MarkdownSection) -> str:
    if has_effective_content(section.direct_content_lines):
        return "effective"
    if section.child_count > 0:
        return "parent_without_direct_content"
    normalized_lines = [
        normalize_content_line(line) for line in section.direct_content_lines if line.strip()
    ]
    if not normalized_lines:
        return "empty_section"
    if all(is_invalid_placeholder(line) for line in normalized_lines):
        return "placeholder_only_section"
    if all(is_image_residual_only(line) for line in normalized_lines):
        return "image_residual_only_section"
    return "review_required"


def has_effective_content(lines: list[str]) -> bool:
    for line in lines:
        stripped = normalize_content_line(line)
        if not stripped:
            continue
        if is_invalid_placeholder(stripped) or is_image_residual_only(stripped):
            continue
        if is_table_or_list_line(stripped):
            return True
        if PARAMETER_RE.search(stripped):
            return True
        if len(stripped) >= 2:
            return True
    return False


def normalize_content_line(line: str) -> str:
    cleaned = MARKDOWN_IMAGE_RE.sub("", line)
    cleaned = HTML_IMG_RE.sub("", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()


def is_invalid_placeholder(text: str) -> bool:
    normalized = text.strip().strip("。.!！；;：:")
    return normalized.lower() in PLACEHOLDER_TEXTS


def is_image_residual_only(text: str) -> bool:
    normalized = text.strip().strip("。.!！；;：:")
    return any(normalized == item or normalized.startswith(item) for item in IMAGE_ONLY_TEXTS)


def is_table_or_list_line(text: str) -> bool:
    stripped = text.strip()
    if stripped.startswith(("-", "*", "+", "|", ">")):
        return True
    return bool(re.match(r"^\d+[.、)]\s*\S+", stripped))


def build_section_record(section: MarkdownSection, reason: str) -> dict[str, Any]:
    data = asdict(section)
    data.pop("start_index", None)
    data.pop("end_index", None)
    data["section_path"] = " / ".join(section.path)
    data["reason"] = reason
    return data


def build_cleanup_report(
    removed_sections: list[dict[str, Any]],
    kept_empty_like_sections: list[dict[str, Any]],
    warnings: list[str],
    image_residuals: list[dict[str, Any]] | None = None,
    rewrites: list[dict[str, Any]] | None = None,
    input_exists: bool = True,
) -> dict[str, Any]:
    image_residuals = image_residuals or []
    rewrites = rewrites or []
    needs_human_review = [item for item in image_residuals if item.get("needs_human_review")]
    return {
        "input_exists": input_exists,
        "passed": not kept_empty_like_sections and not needs_human_review,
        "removed_sections": removed_sections,
        "kept_empty_like_sections": kept_empty_like_sections,
        "empty_sections": removed_sections,
        "image_residuals": image_residuals,
        "rewrites": rewrites,
        "rewritten_expressions": rewrites,
        "needs_human_review": needs_human_review,
        "external_references": [],
        "recommendations": build_cleanup_recommendations(
            kept_empty_like_sections, needs_human_review
        ),
        "warnings": warnings,
        "summary": {
            "removed_section_count": len(removed_sections),
            "kept_empty_like_section_count": len(kept_empty_like_sections),
            "image_residual_count": len(image_residuals),
            "rewrite_count": len(rewrites),
            "needs_human_review_count": len(needs_human_review),
        },
    }


def build_cleanup_recommendations(
    kept_empty_like_sections: list[dict[str, Any]],
    needs_human_review: list[dict[str, Any]],
) -> list[str]:
    recommendations = []
    if kept_empty_like_sections:
        recommendations.append("请人工复核保留的弱内容或父级空章节，确认是否需要补充概述。")
    if needs_human_review:
        recommendations.append("请人工复核带编号的图表引用，确认改写后的指向是否足够清晰。")
    return recommendations


def write_text_if_requested(output_path: Path | str | None, markdown: str) -> None:
    if output_path is None:
        return
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(markdown, encoding="utf-8")


def write_json_if_requested(report_path: Path | str | None, payload: dict[str, Any]) -> None:
    if report_path is None:
        return
    path = Path(report_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
