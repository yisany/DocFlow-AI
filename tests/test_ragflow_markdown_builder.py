import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from docx_parser.pipeline.processors.ragflow_markdown_builder import (
    build_ragflow_markdown,
    build_ragflow_markdown_from_file,
    parse_ragflow_sections,
)


class RagflowMarkdownBuilderTest(TestCase):
    def test_build_ragflow_markdown_keeps_section_order_and_removes_images(self):
        kb_markdown = """# 测试文档

## 准备工作

检查工具，准备 FRP 风管。

![工具图](assets/tool.png)

### 材料检查

确认 FRP 风管和密封垫。

<img src="assets/material.png" alt="材料">

## 安装要求

坡度按原文要求执行。
"""

        result = build_ragflow_markdown(kb_markdown, document_meta={"doc_id": "sample"})

        self.assertIn("## 准备工作", result.markdown)
        self.assertIn("### 材料检查", result.markdown)
        self.assertIn("## 安装要求", result.markdown)
        self.assertIn("RAGFlow 召回增强", result.markdown)
        self.assertIn("章节摘要", result.markdown)
        self.assertIn("可回答问题", result.markdown)
        self.assertIn("检索关键词", result.markdown)
        self.assertIn("术语别名", result.markdown)
        self.assertNotIn("![工具图]", result.markdown)
        self.assertNotIn("<img", result.markdown)
        self.assertEqual(
            [section.title for section in result.sections], ["准备工作", "材料检查", "安装要求"]
        )
        self.assertEqual(result.report["section_count"], 3)
        self.assertGreaterEqual(result.report["question_count"], 4)
        self.assertGreaterEqual(result.report["keyword_count"], 5)
        self.assertGreaterEqual(result.report["alias_count"], 1)
        self.assertEqual(result.report["document_meta"]["doc_id"], "sample")

    def test_build_ragflow_markdown_writes_output_and_report(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            output_path = root / "README.ragflow.md"
            report_path = root / "intermediate" / "ragflow_markdown_report.json"

            result = build_ragflow_markdown(
                "## 章节一\n\n正文\n",
                output_path=output_path,
                report_path=report_path,
            )

            self.assertEqual(output_path.read_text(encoding="utf-8"), result.markdown)
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertTrue(report["input_exists"])
            self.assertTrue(report["output_written"])
            self.assertEqual(report["section_count"], 1)
            self.assertEqual(report["summary_count"], 1)
            self.assertGreaterEqual(report["question_count"], 2)
            self.assertEqual(report["warnings"], [])

    def test_build_ragflow_markdown_from_file_handles_missing_input(self):
        with TemporaryDirectory() as tmp:
            report_path = Path(tmp) / "intermediate" / "ragflow_markdown_report.json"

            result = build_ragflow_markdown_from_file(
                Path(tmp) / "README.kb.md", report_path=report_path
            )

            self.assertEqual(result.markdown, "")
            self.assertFalse(result.report["input_exists"])
            self.assertFalse(result.report["output_written"])
            self.assertIn("input_missing:", result.report["warnings"][0])
            self.assertTrue(report_path.exists())

    def test_parse_ragflow_sections_tracks_level_and_path(self):
        sections = parse_ragflow_sections("## 父章节\n\n正文\n\n### 子章节\n\n子正文\n")

        self.assertEqual(sections[0].level, 2)
        self.assertEqual(sections[0].path, ["父章节"])
        self.assertEqual(sections[0].content_line_count, 1)
        self.assertEqual(sections[1].level, 3)
        self.assertEqual(sections[1].path, ["父章节", "子章节"])
        self.assertEqual(sections[1].content_line_count, 1)

    def test_build_ragflow_markdown_inserts_enhancement_after_each_effective_heading(self):
        result = build_ragflow_markdown(
            "## 安装要求\n\nFRP 风管安装坡度为千分之三。\n\n### 密封材料\n\n密封垫使用特氟龙。\n"
        )

        self.assertLess(
            result.markdown.index("## 安装要求"), result.markdown.index("FRP 风管安装坡度")
        )
        self.assertIn("> - 可回答问题：", result.markdown)
        self.assertIn("> - 检索关键词：", result.markdown)
        self.assertIn("FRP：玻璃钢、玻璃纤维增强塑料", result.markdown)
        self.assertIn("千分之三：3‰、0.3%、0.003", result.markdown)
        self.assertIn("特氟龙：PTFE、聚四氟乙烯", result.markdown)
        self.assertNotIn("如下图", result.markdown)
