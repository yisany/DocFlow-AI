import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from docx_parser.pipeline.processors.ragflow_cleanup import (
    cleanup_empty_sections,
    cleanup_empty_sections_from_file,
    parse_markdown_sections,
    rewrite_image_residual_expressions,
)


class RagflowCleanupTest(TestCase):
    def test_cleanup_empty_sections_removes_empty_leaf_heading(self):
        markdown = "# 标题\n\n## 参考规范\n\n## 安装要求\n\n正文内容。\n"

        result = cleanup_empty_sections(markdown)

        self.assertNotIn("## 参考规范", result.markdown)
        self.assertIn("## 安装要求", result.markdown)
        self.assertEqual(result.report["summary"]["removed_section_count"], 1)
        self.assertEqual(result.report["removed_sections"][0]["title"], "参考规范")

    def test_cleanup_empty_sections_removes_placeholder_and_image_residual_only_sections(self):
        markdown = (
            "## 空占位\n\n待补充\n\n## 图片说明\n\n详见照片。\n\n## 有效章节\n\n参数为 10mm。\n"
        )

        result = cleanup_empty_sections(markdown)

        self.assertNotIn("## 空占位", result.markdown)
        self.assertNotIn("待补充", result.markdown)
        self.assertNotIn("## 图片说明", result.markdown)
        self.assertIn("参数为 10mm", result.markdown)
        reasons = {item["reason"] for item in result.report["removed_sections"]}
        self.assertIn("placeholder_only_section", reasons)
        self.assertIn("image_residual_only_section", reasons)

    def test_cleanup_empty_sections_keeps_lists_tables_and_parameters(self):
        markdown = """## 列表章节

- 检查工具

## 表格章节

| 项目 | 要求 |
|---|---|
| 坡度 | 3‰ |

## 参数章节

安装间距 500mm。
"""

        result = cleanup_empty_sections(markdown)

        self.assertIn("## 列表章节", result.markdown)
        self.assertIn("## 表格章节", result.markdown)
        self.assertIn("## 参数章节", result.markdown)
        self.assertEqual(result.report["removed_sections"], [])

    def test_cleanup_empty_sections_keeps_parent_without_direct_content_for_review(self):
        markdown = "## 作业要领\n\n### 安装要求\n\n安装前检查工具。\n"

        result = cleanup_empty_sections(markdown)

        self.assertIn("## 作业要领", result.markdown)
        self.assertIn("### 安装要求", result.markdown)
        self.assertEqual(result.report["kept_empty_like_sections"][0]["title"], "作业要领")
        self.assertEqual(
            result.report["kept_empty_like_sections"][0]["reason"], "parent_without_direct_content"
        )

    def test_cleanup_empty_sections_from_file_writes_output_and_report(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            input_path = root / "README.kb.md"
            output_path = root / "README.cleaned.md"
            report_path = root / "intermediate" / "ragflow_cleanup_report.json"
            input_path.write_text("## 空章节\n\n## 正文\n\n内容。\n", encoding="utf-8")

            result = cleanup_empty_sections_from_file(
                input_path, output_path=output_path, report_path=report_path
            )

            self.assertEqual(output_path.read_text(encoding="utf-8"), result.markdown)
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertTrue(report["input_exists"])
            self.assertEqual(report["summary"]["removed_section_count"], 1)

    def test_parse_markdown_sections_records_paths_and_direct_content(self):
        sections = parse_markdown_sections("# 标题\n\n## 父\n\n### 子\n\n正文\n")

        self.assertEqual([section.title for section in sections], ["标题", "父", "子"])
        self.assertEqual(sections[2].path, ["标题", "父", "子"])
        self.assertEqual(sections[2].direct_content_lines, ["", "正文"])

    def test_rewrite_image_residual_keeps_valid_requirement_and_removes_photo_dependency(self):
        markdown = "## 排水要求\n\n风管低处需设置排水点，排水点样式详见照片。\n"

        result = cleanup_empty_sections(markdown)

        self.assertIn("风管低处需设置排水点。", result.markdown)
        self.assertIn("具体样式需结合原始文件或现场标准确认。", result.markdown)
        self.assertNotIn("详见照片", result.markdown)
        self.assertEqual(result.report["rewrites"][0]["rule_name"], "image_dependency_phrase")

    def test_rewrite_image_residual_rewrites_pure_image_dependent_sentence(self):
        markdown = "## 安装方式\n\n安装方式如下图所示。\n"

        result = cleanup_empty_sections(markdown)

        self.assertNotIn("如下图", result.markdown)
        self.assertIn("具体方式需结合原始文件或现场标准确认。", result.markdown)

    def test_rewrite_image_residual_marks_numbered_figure_for_review(self):
        rewritten, residuals, rewrites, warnings = rewrite_image_residual_expressions(
            "连接节点见图3。\n"
        )

        self.assertEqual(rewritten, "连接节点需结合原始文件中的图3确认。\n")
        self.assertTrue(residuals[0]["needs_human_review"])
        self.assertEqual(rewrites[0]["rule_name"], "numbered_image_reference")
        self.assertEqual(warnings, ["image_residual_needs_review:1"])

    def test_rewrite_image_residual_covers_position_and_picture_phrases(self):
        markdown = "上图为安装示意。\n照片如下。\n"

        rewritten, residuals, rewrites, warnings = rewrite_image_residual_expressions(markdown)

        self.assertNotIn("上图", rewritten)
        self.assertNotIn("照片如下", rewritten)
        self.assertEqual(len(residuals), 2)
        self.assertEqual(len(rewrites), 2)
        self.assertEqual(warnings, [])

    def test_rewrite_image_residual_covers_table_screenshot_reference(self):
        markdown = "材料规格如下表。\n"

        rewritten, residuals, rewrites, _ = rewrite_image_residual_expressions(markdown)

        self.assertNotIn("如下表", rewritten)
        self.assertIn("当前知识库版本未保留图片", rewritten)
        self.assertEqual(residuals[0]["rule_name"], "image_dependency_phrase")
        self.assertFalse(rewrites[0]["needs_human_review"])
