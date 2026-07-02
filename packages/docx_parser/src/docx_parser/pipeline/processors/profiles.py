from dataclasses import replace

from document_parser import (
    BlockType,
    ExtractedDocument,
    ExtractionCapability,
    ParseOptions,
    ParserCapability,
)

JOB_GUIDE_SECTIONS = (
    (
        "1. 作业流程",
        ("准备工作", "领料清洗", "下料", "法兰", "支架安装", "风管安装", "质量检查", "测试"),
    ),
    ("2. 作业要领及标准", ("作业要领", "标准", "要求", "安装", "施工")),
    ("3. 检查要领及标准", ("检查要领", "检查", "验收", "质量")),
    ("4. 安全提示", ("安全提示", "安全", "注意事项")),
    ("5. 重要提示", ("重要提示", "提示", "特别注意")),
    ("6. 参考规范", ("参考规范", "规范", "标准号", "GB", "JGJ")),
)


class GenericParser:
    capability = ParserCapability(
        parser_id="generic",
        supported_doc_types=frozenset({"txt", "md", "docx"}),
        required_extraction_capabilities=frozenset({ExtractionCapability.PARAGRAPHS}),
        optional_extraction_capabilities=frozenset(
            {
                ExtractionCapability.HEADINGS,
                ExtractionCapability.LISTS,
                ExtractionCapability.TABLES_BASIC,
                ExtractionCapability.MEDIA_REF,
                ExtractionCapability.SOURCE_LOCATION,
                ExtractionCapability.SOURCE_SPAN,
                ExtractionCapability.METADATA,
            }
        ),
        output_semantics=frozenset(
            {"preserved_reading_order", "basic_structure", "basic_chunk_hints"}
        ),
        is_fallback=True,
        parser_version="1",
    )

    def process(self, document: ExtractedDocument, options: ParseOptions) -> ExtractedDocument:
        heading_indexes = tuple(
            block.order_index for block in document.blocks if block.type is BlockType.HEADING
        )
        available = {
            ExtractionCapability(value)
            for value in document.source_metadata.get("extraction_capabilities", ())
        }
        missing_optional = self.capability.optional_extraction_capabilities - available
        warnings = document.warnings
        if missing_optional:
            missing_names = ", ".join(sorted(missing_optional))
            warnings += (f"optional extraction capabilities unavailable: {missing_names}",)
        return replace(
            document,
            source_metadata={
                **document.source_metadata,
                "parser_id": self.capability.parser_id,
                "chunk_hints": {"heading_order_indexes": heading_indexes},
            },
            warnings=warnings,
        )

    def build_structure(self, cleaned_markdown: str, title: str) -> dict[str, object]:
        return {
            "title": title,
            "parser_id": self.capability.parser_id,
            "content": cleaned_markdown.strip(),
        }

    def render_markdown(self, structure: dict[str, object]) -> str:
        title = str(structure["title"])
        content = str(structure.get("content", "")).strip()
        if content.startswith("# "):
            return content + "\n"
        return f"# {title}\n\n{content}\n" if content else f"# {title}\n"


class JobGuideParser:
    capability = ParserCapability(
        parser_id="job-guide",
        supported_doc_types=frozenset({"docx"}),
        required_extraction_capabilities=frozenset(
            {
                ExtractionCapability.HEADINGS,
                ExtractionCapability.PARAGRAPHS,
                ExtractionCapability.TABLES_STRUCTURED,
                ExtractionCapability.MEDIA_REF,
                ExtractionCapability.MEDIA_EXTRACT,
                ExtractionCapability.SOURCE_LOCATION,
            }
        ),
        optional_extraction_capabilities=frozenset({ExtractionCapability.METADATA}),
        output_semantics=frozenset(
            {"procedure_steps", "quality_standards", "safety_notes", "references"}
        ),
        is_fallback=False,
        parser_version="1",
    )

    def process(self, document: ExtractedDocument, options: ParseOptions) -> ExtractedDocument:
        current_section = JOB_GUIDE_SECTIONS[0][0]
        blocks = []
        for block in document.blocks:
            matched = _match_job_guide_section(block.text)
            if matched is not None:
                current_section = matched
            blocks.append(
                replace(block, metadata={**block.metadata, "job_guide_section": current_section})
            )
        return replace(
            document,
            blocks=tuple(blocks),
            source_metadata={**document.source_metadata, "parser_id": self.capability.parser_id},
        )

    def build_structure(self, cleaned_markdown: str, title: str) -> dict[str, object]:
        buckets = {section: [] for section, _ in JOB_GUIDE_SECTIONS}
        current = JOB_GUIDE_SECTIONS[0][0]
        for raw_line in cleaned_markdown.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            matched = _match_job_guide_section(line)
            if matched is not None:
                current = matched
            buckets[current].append(line)

        sections = []
        for section, _ in JOB_GUIDE_SECTIONS:
            content = "\n".join(_dedupe_preserve_order(buckets[section])).strip()
            sections.append({"title": section, "content": content})
        return {"title": title, "parser_id": self.capability.parser_id, "sections": sections}

    def render_markdown(self, structure: dict[str, object]) -> str:
        lines = [
            f"# {structure['title']}",
            "",
            "## 文档信息",
            "",
            "| 字段 | 内容 |",
            "|---|---|",
            f"| 标题 | {structure['title']} |",
            "",
        ]
        for section in structure["sections"]:
            lines.append(f"## {section['title']}")
            lines.append("")
            content = str(section.get("content", "")).strip()
            lines.append(content if content else "_未从原文中识别到明确内容。_")
            lines.append("")
        return "\n".join(lines).strip() + "\n"


def get_parser_processor(parser_id: str) -> GenericParser | JobGuideParser:
    if parser_id == "generic":
        return GenericParser()
    if parser_id == "job-guide":
        return JobGuideParser()
    raise ValueError(f"unsupported DOCX parser: {parser_id}")


def parser_processors() -> tuple[GenericParser | JobGuideParser, ...]:
    return GenericParser(), JobGuideParser()


def _match_job_guide_section(text: str) -> str | None:
    for section, keywords in JOB_GUIDE_SECTIONS:
        if any(keyword in text for keyword in keywords):
            return section
    return None


def _dedupe_preserve_order(items: list[str]) -> list[str]:
    seen = set()
    output = []
    for item in items:
        if item in seen:
            continue
        seen.add(item)
        output.append(item)
    return output
