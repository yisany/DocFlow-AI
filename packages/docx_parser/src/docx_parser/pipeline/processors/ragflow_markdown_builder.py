from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from docx_parser.pipeline.processors.ragflow_terms import find_term_aliases

HEADING_RE = re.compile(r"^(#{2,3})\s+(.+?)\s*#*\s*$")
MARKDOWN_IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]+\)")
HTML_IMG_RE = re.compile(r"<\s*img\b[^>]*>", re.IGNORECASE)
SENTENCE_SPLIT_RE = re.compile(r"(?<=[。！？；.!?;])")
NUMBER_WITH_UNIT_RE = re.compile(
    r"\d+(?:\.\d+)?\s*(?:mm|cm|m|kg|g|MPa|Pa|%|‰|度|℃|°C)?", re.IGNORECASE
)
MODEL_RE = re.compile(r"\b[A-Z]{2,}[A-Z0-9-]*\b")
IMAGE_DEPENDENCY_WORDS = ("图", "图片", "照片", "如图", "下图", "上图", "详见图", "见图")
ACTION_WORDS = (
    "安装",
    "检查",
    "切割",
    "连接",
    "密封",
    "固定",
    "包覆",
    "调配",
    "清理",
    "验收",
    "施工",
    "处理",
    "执行",
)
MATERIAL_WORDS = (
    "风管",
    "法兰",
    "密封垫",
    "垫料",
    "树脂",
    "螺栓",
    "玻纤布",
    "特氟龙",
    "不锈钢",
    "FRP",
    "SUS304",
)


@dataclass(frozen=True)
class RagflowSection:
    level: int
    title: str
    path: list[str]
    line_no: int
    content_line_count: int = 0


@dataclass(frozen=True)
class RagflowMarkdownBuildResult:
    markdown: str
    sections: list[RagflowSection]
    report: dict[str, Any]


@dataclass(frozen=True)
class RagflowSectionEnhancement:
    section: RagflowSection
    summary: str
    questions: list[str]
    keywords: list[str]
    aliases: list[dict[str, Any]]
    skipped_reason: str | None = None


def build_ragflow_markdown(
    kb_markdown: str,
    document_meta: dict[str, Any] | None = None,
    output_path: Path | str | None = None,
    report_path: Path | str | None = None,
) -> RagflowMarkdownBuildResult:
    """Build the first RAGFlow-oriented Markdown version from README.kb.md text."""

    warnings: list[str] = []
    cleaned_markdown = strip_image_references(kb_markdown)
    enhanced_markdown, sections, enhancements = build_enhanced_markdown(cleaned_markdown)

    if not kb_markdown.strip():
        warnings.append("empty_input")
    if not sections:
        warnings.append("no_level_2_or_3_sections")

    written_output_path = write_text_if_requested(output_path, enhanced_markdown)
    report = build_ragflow_report(
        input_exists=True,
        output_written=written_output_path is not None,
        warnings=warnings,
        sections=sections,
        enhancements=enhancements,
        document_meta=document_meta,
        output_path=written_output_path,
    )
    write_json_if_requested(report_path, report)
    return RagflowMarkdownBuildResult(markdown=enhanced_markdown, sections=sections, report=report)


def build_ragflow_markdown_from_file(
    input_path: Path | str,
    output_path: Path | str | None = None,
    document_meta: dict[str, Any] | None = None,
    report_path: Path | str | None = None,
) -> RagflowMarkdownBuildResult:
    """Read README.kb.md and build README.ragflow.md plus an optional report."""

    source_path = Path(input_path)
    if not source_path.exists():
        warnings = [f"input_missing:{source_path}"]
        report = build_ragflow_report(
            input_exists=False,
            output_written=False,
            warnings=warnings,
            sections=[],
            document_meta=document_meta,
            output_path=None,
        )
        write_json_if_requested(report_path, report)
        return RagflowMarkdownBuildResult(markdown="", sections=[], report=report)

    return build_ragflow_markdown(
        kb_markdown=source_path.read_text(encoding="utf-8"),
        document_meta=document_meta,
        output_path=output_path,
        report_path=report_path,
    )


def parse_ragflow_sections(markdown: str) -> list[RagflowSection]:
    sections, _ = collect_ragflow_sections(markdown)
    return sections


def build_enhanced_markdown(
    markdown: str,
) -> tuple[str, list[RagflowSection], list[RagflowSectionEnhancement]]:
    sections, section_contents = collect_ragflow_sections(markdown)
    enhancements = [
        build_section_enhancement(section, section_contents.get(section.line_no, []))
        for section in sections
    ]
    enhancements_by_line = {
        enhancement.section.line_no: enhancement
        for enhancement in enhancements
        if enhancement.skipped_reason is None
    }

    output_lines: list[str] = []
    for line_no, line in enumerate(markdown.splitlines(), start=1):
        output_lines.append(line)
        enhancement = enhancements_by_line.get(line_no)
        if enhancement:
            output_lines.extend(render_enhancement_block(enhancement))

    return "\n".join(output_lines).rstrip() + "\n", sections, enhancements


def collect_ragflow_sections(markdown: str) -> tuple[list[RagflowSection], dict[int, list[str]]]:
    sections: list[RagflowSection] = []
    section_indexes: list[int] = []
    section_contents: dict[int, list[str]] = {}
    current_h2: str | None = None

    for line_no, line in enumerate(markdown.splitlines(), start=1):
        match = HEADING_RE.match(line.strip())
        if not match:
            if section_indexes and line.strip():
                last_index = section_indexes[-1]
                current = sections[last_index]
                section_contents.setdefault(current.line_no, []).append(line.strip())
                sections[last_index] = RagflowSection(
                    level=current.level,
                    title=current.title,
                    path=current.path,
                    line_no=current.line_no,
                    content_line_count=current.content_line_count + 1,
                )
            continue

        level = len(match.group(1))
        title = match.group(2).strip()
        if level == 2:
            current_h2 = title
            path = [title]
        else:
            path = [current_h2, title] if current_h2 else [title]
            path = [item for item in path if item]

        sections.append(RagflowSection(level=level, title=title, path=path, line_no=line_no))
        section_indexes.append(len(sections) - 1)

    return sections, section_contents


def build_section_enhancement(
    section: RagflowSection, content_lines: list[str]
) -> RagflowSectionEnhancement:
    content = normalize_section_content(content_lines)
    if not content:
        return RagflowSectionEnhancement(section, "", [], [], [], "empty_section")
    if contains_image_dependency(section.title):
        return RagflowSectionEnhancement(section, "", [], [], [], "image_dependent_title")

    aliases = find_term_aliases(" ".join([section.title, *section.path, content]))
    keywords = extract_keywords(section, content, aliases)
    questions = generate_questions(section, content, keywords, aliases)
    summary = build_section_summary(section, content)
    return RagflowSectionEnhancement(section, summary, questions, keywords, aliases)


def normalize_section_content(content_lines: list[str]) -> str:
    cleaned_lines = []
    for line in content_lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("> [!NOTE] RAGFlow"):
            continue
        if contains_image_dependency(stripped):
            continue
        cleaned_lines.append(re.sub(r"\s+", " ", stripped))
    return " ".join(cleaned_lines).strip()


def build_section_summary(section: RagflowSection, content: str) -> str:
    sentence = first_sentence(content)
    if len(sentence) > 90:
        sentence = sentence[:87].rstrip() + "..."
    return f"本节围绕“{section.title}”，主要说明：{sentence}"


def generate_questions(
    section: RagflowSection,
    content: str,
    keywords: list[str],
    aliases: list[dict[str, Any]],
) -> list[str]:
    title = section.title
    questions = [
        f"{title}主要说明了哪些内容？",
        f"{title}需要关注哪些要求？",
    ]
    if any(word in content or word in title for word in ACTION_WORDS):
        questions.append(f"{title}应该如何执行？")
    if any(word in content or word in title for word in MATERIAL_WORDS):
        questions.append(f"{title}涉及哪些材料或部件？")
    if NUMBER_WITH_UNIT_RE.search(content):
        questions.append(f"{title}中的参数或数值要求是多少？")
    if aliases:
        canonical = str(aliases[0]["term"])
        questions.append(f"{canonical}在{title}中有哪些相关要求？")

    safe_questions = []
    for question in questions:
        if contains_image_dependency(question):
            continue
        if question not in safe_questions:
            safe_questions.append(question)
        if len(safe_questions) == 5:
            break
    return safe_questions[:5]


def extract_keywords(
    section: RagflowSection,
    content: str,
    aliases: list[dict[str, Any]],
) -> list[str]:
    candidates: list[str] = []
    candidates.extend(section.path)
    candidates.extend(match_known_words(content, ACTION_WORDS))
    candidates.extend(match_known_words(content, MATERIAL_WORDS))
    candidates.extend(match_known_words(section.title, ACTION_WORDS))
    candidates.extend(match_known_words(section.title, MATERIAL_WORDS))
    candidates.extend(match_regex_values(NUMBER_WITH_UNIT_RE, content))
    candidates.extend(match_regex_values(MODEL_RE, content))
    for alias in aliases:
        candidates.append(str(alias["term"]))
        candidates.extend(str(item) for item in alias["aliases"])

    candidates.extend(extract_short_phrases(content))
    return unique_keywords(candidates, limit=15)


def match_known_words(text: str, words: tuple[str, ...]) -> list[str]:
    return [word for word in words if word in text]


def match_regex_values(pattern: re.Pattern[str], text: str) -> list[str]:
    return [
        match.group(0).replace(" ", "")
        for match in pattern.finditer(text)
        if match.group(0).strip()
    ]


def extract_short_phrases(text: str) -> list[str]:
    phrases: list[str] = []
    for raw in re.split(r"[，,。；;：:\s、（）()\[\]【】]+", text):
        phrase = raw.strip("-_ ")
        if 2 <= len(phrase) <= 14 and not contains_image_dependency(phrase):
            phrases.append(phrase)
    return phrases


def unique_keywords(candidates: list[str], limit: int) -> list[str]:
    keywords: list[str] = []
    for candidate in candidates:
        value = candidate.strip()
        if not value or len(value) > 24 or contains_image_dependency(value):
            continue
        if value not in keywords:
            keywords.append(value)
        if len(keywords) == limit:
            break
    return keywords


def first_sentence(content: str) -> str:
    for part in SENTENCE_SPLIT_RE.split(content):
        sentence = part.strip()
        if sentence:
            return sentence
    return content.strip()


def render_enhancement_block(enhancement: RagflowSectionEnhancement) -> list[str]:
    lines = [
        "",
        "> [!NOTE] RAGFlow 召回增强",
        f"> - 章节摘要：{enhancement.summary}",
    ]
    if enhancement.questions:
        lines.append("> - 可回答问题：")
        lines.extend(f">   - {question}" for question in enhancement.questions)
    if enhancement.keywords:
        lines.append(f"> - 检索关键词：{'、'.join(enhancement.keywords)}")
    if enhancement.aliases:
        alias_text = "；".join(
            f"{alias['term']}：{'、'.join(str(item) for item in alias['aliases'])}"
            for alias in enhancement.aliases
        )
        lines.append(f"> - 术语别名：{alias_text}")
    lines.append("")
    return lines


def contains_image_dependency(text: str) -> bool:
    return any(word in text for word in IMAGE_DEPENDENCY_WORDS)


def strip_image_references(markdown: str) -> str:
    output_lines: list[str] = []
    for line in markdown.splitlines():
        cleaned = strip_image_references_from_line(line)
        if line.strip() and not cleaned.strip():
            continue
        output_lines.append(cleaned.rstrip())
    return "\n".join(output_lines).rstrip() + "\n"


def strip_image_references_from_line(line: str) -> str:
    cleaned = MARKDOWN_IMAGE_RE.sub("", line)
    cleaned = HTML_IMG_RE.sub("", cleaned)
    return cleaned.rstrip()


def build_ragflow_report(
    input_exists: bool,
    output_written: bool,
    warnings: list[str],
    sections: list[RagflowSection],
    enhancements: list[RagflowSectionEnhancement] | None = None,
    document_meta: dict[str, Any] | None = None,
    output_path: str | None = None,
) -> dict[str, Any]:
    enhancements = enhancements or []
    enhanced_sections = [item for item in enhancements if item.skipped_reason is None]
    return {
        "input_exists": input_exists,
        "section_count": len(sections),
        "output_written": output_written,
        "warnings": warnings,
        "document_meta": document_meta or {},
        "output_path": output_path,
        "summary_count": len([item for item in enhanced_sections if item.summary]),
        "question_count": sum(len(item.questions) for item in enhanced_sections),
        "keyword_count": sum(len(item.keywords) for item in enhanced_sections),
        "alias_count": sum(len(item.aliases) for item in enhanced_sections),
        "sections": [build_section_report(item) for item in enhancements]
        or [asdict(section) for section in sections],
    }


def build_section_report(enhancement: RagflowSectionEnhancement) -> dict[str, Any]:
    section_report = asdict(enhancement.section)
    section_report.update(
        {
            "summary_generated": bool(enhancement.summary),
            "question_count": len(enhancement.questions),
            "keyword_count": len(enhancement.keywords),
            "alias_count": len(enhancement.aliases),
            "skipped_reason": enhancement.skipped_reason,
            "keywords": enhancement.keywords,
            "questions": enhancement.questions,
            "aliases": enhancement.aliases,
        }
    )
    return section_report


def write_text_if_requested(output_path: Path | str | None, markdown: str) -> str | None:
    if output_path is None:
        return None
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(markdown, encoding="utf-8")
    return str(path)


def write_json_if_requested(report_path: Path | str | None, payload: dict[str, Any]) -> None:
    if report_path is None:
        return
    path = Path(report_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
