import zipfile
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from docx_parser.pipeline.convert import (
    convert_document,
    make_output_dir,
    markdown_filename_for_source,
)
from docx_parser.pipeline.converters.office_convert import NormalizedDocument


class ConvertPipelineTest(TestCase):
    def test_markdown_filename_for_source_replaces_spaces_and_uses_md_suffix(self):
        filename = markdown_filename_for_source(Path("MDU-006_螺旋 风管安装.docx"))

        self.assertEqual(filename, "MDU-006_螺旋_风管安装.md")

    def test_markdown_filename_for_source_prefers_explicit_output_stem(self):
        filename = markdown_filename_for_source(
            Path("550e8400-e29b-41d4-a716-446655440000_MDU-006_螺旋风管安装.docx"),
            output_stem="MDU-006_螺旋风管安装",
        )

        self.assertEqual(filename, "MDU-006_螺旋风管安装.md")

    def test_make_output_dir_appends_sanitized_source_name(self):
        output_dir = make_output_dir(Path("output"), Path("MDU-006_螺旋 风管安装.docx"))

        self.assertEqual(output_dir, Path("output") / "MDU-006_螺旋_风管安装")

    def test_convert_document_prints_step_hints(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.docx"
            source.write_bytes(b"docx")
            output = root / "output"
            normalized_docx = output / "intermediate" / "normalized.docx"

            def fake_normalize(input_file, intermediate_dir, create_pdf=True):
                intermediate_dir.mkdir(parents=True, exist_ok=True)
                normalized_docx.write_bytes(b"docx")
                return NormalizedDocument(input_file, normalized_docx, None)

            with (
                patch("docx_parser.pipeline.convert.normalize_input", side_effect=fake_normalize),
                patch("docx_parser.pipeline.convert.extract_with_pandoc", return_value=False),
                patch(
                    "docx_parser.pipeline.convert.extract_with_mammoth_fallback",
                    return_value="准备工作\n正文\n",
                ),
                patch(
                    "docx_parser.pipeline.convert.extract_docx_structure",
                    return_value={"paragraphs": [], "tables": []},
                ),
                patch("docx_parser.pipeline.convert.extract_docx_images", return_value=[]),
                patch("sys.stdout", new_callable=StringIO) as stdout,
            ):
                convert_document(
                    input_file=source,
                    output_dir=output,
                    render_page_images=True,
                    keep_intermediate=True,
                )

            output_text = stdout.getvalue()
            self.assertIn(f"待转换文件：{source.resolve()}", output_text)
            self.assertIn("正在执行步骤1【准备输出目录】", output_text)
            self.assertIn("正在执行步骤3【提取 Markdown 文本和图片】", output_text)
            self.assertIn("正在执行步骤8【知识库入库增强】", output_text)
            self.assertIn("正在执行步骤8.4【清理 RAGFlow 入库残留内容】", output_text)
            self.assertIn("正在执行步骤8.5【生成 RAGFlow 召回增强版 Markdown】", output_text)
            self.assertIn("正在执行步骤9【校验并打包】", output_text)

    def test_convert_document_rejects_doc_input(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.docs"
            source.write_bytes(b"docs")

            with self.assertRaisesRegex(ValueError, "仅支持 .docx"):
                convert_document(input_file=source, output_dir=root / "output")

    def test_convert_document_continues_when_docx_to_pdf_fails(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.docx"
            source.write_bytes(b"docx")
            output = root / "output"
            normalized_docx = output / "intermediate" / "normalized.docx"

            def fake_normalize(input_file, intermediate_dir, create_pdf=True):
                intermediate_dir.mkdir(parents=True, exist_ok=True)
                normalized_docx.write_bytes(b"docx")
                return NormalizedDocument(input_file, normalized_docx, None)

            with (
                patch("docx_parser.pipeline.convert.normalize_input", side_effect=fake_normalize),
                patch("docx_parser.pipeline.convert.extract_with_pandoc", return_value=False),
                patch(
                    "docx_parser.pipeline.convert.extract_with_mammoth_fallback",
                    return_value="准备工作\n正文\n",
                ),
                patch(
                    "docx_parser.pipeline.convert.extract_docx_structure",
                    return_value={"paragraphs": [], "tables": []},
                ),
                patch("docx_parser.pipeline.convert.extract_docx_images", return_value=[]),
            ):
                result = convert_document(
                    input_file=source,
                    output_dir=output,
                    render_page_images=True,
                    keep_intermediate=True,
                )

            self.assertTrue(result.markdown_path.exists())
            self.assertEqual(result.markdown_path.name, "sample.md")
            self.assertEqual(result.kb_markdown_path.name, "sample.kb.md")
            self.assertEqual(result.ragflow_markdown_path.name, "sample.ragflow.md")
            self.assertTrue(result.images_json_path.exists())
            self.assertTrue(result.chunks_json_path.exists())
            self.assertTrue(result.ragflow_cleanup_report_path.exists())
            self.assertTrue(result.ragflow_report_path.exists())
            self.assertEqual(
                "[]", (output / "intermediate" / "pages.json").read_text(encoding="utf-8").strip()
            )

    def test_convert_document_writes_intermediates_and_final_readme(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.docx"
            source.write_bytes(b"docx")
            output = root / "output"
            normalized_docx = output / "intermediate" / "normalized.docx"
            normalized_pdf = output / "intermediate" / "normalized.pdf"

            def fake_normalize(input_file, intermediate_dir, create_pdf=True):
                intermediate_dir.mkdir(parents=True, exist_ok=True)
                normalized_docx.write_bytes(b"docx")
                normalized_pdf.write_bytes(b"%PDF")
                return NormalizedDocument(input_file, normalized_docx, normalized_pdf)

            def fake_render(pdf_file, assets_dir, dpi=160):
                assets_dir.mkdir(parents=True, exist_ok=True)
                (assets_dir / "page-01.png").write_bytes(b"png")
                return [{"page": 1, "path": "assets/page-01.png"}]

            with (
                patch("docx_parser.pipeline.convert.normalize_input", side_effect=fake_normalize),
                patch("docx_parser.pipeline.convert.extract_with_pandoc", return_value=False),
                patch(
                    "docx_parser.pipeline.convert.extract_with_mammoth_fallback",
                    return_value="准备工作\n尺寸 10 mm\n",
                ),
                patch(
                    "docx_parser.pipeline.convert.extract_docx_structure",
                    return_value={"paragraphs": [], "tables": []},
                ),
                patch("docx_parser.pipeline.convert.extract_docx_images", return_value=[]),
                patch(
                    "docx_parser.pipeline.convert.render_pdf_pages", side_effect=fake_render
                ) as render_pages,
            ):
                result = convert_document(
                    input_file=source,
                    output_dir=output,
                    render_page_images=True,
                    create_zip=True,
                    keep_intermediate=True,
                    llm_rewrite=True,
                    no_llm=True,
                )

            self.assertTrue((output / "intermediate" / "raw.md").exists())
            self.assertTrue((output / "intermediate" / "cleaned.md").exists())
            self.assertTrue((output / "intermediate" / "structure.json").exists())
            self.assertTrue((output / "intermediate" / "pages.json").exists())
            self.assertTrue((output / "intermediate" / "assets_manifest.json").exists())
            self.assertTrue((output / "intermediate" / "image_refs.json").exists())
            self.assertTrue((output / "intermediate" / "image_processing_candidates.json").exists())
            self.assertTrue((output / "intermediate" / "image_vision_results.json").exists())
            self.assertTrue((output / "intermediate" / "image_semantic_checks.json").exists())
            self.assertTrue((output / "intermediate" / "image_decisions.json").exists())
            self.assertTrue((output / "intermediate" / "image_knowledge_blocks.json").exists())
            self.assertTrue((output / "intermediate" / "kb_quality_review.json").exists())
            self.assertTrue((output / "intermediate" / "markdown_structure_review.json").exists())
            self.assertTrue((output / "intermediate" / "sample.kb.before_cleanup.md").exists())
            self.assertTrue((output / "intermediate" / "ragflow_cleanup_report.json").exists())
            self.assertTrue((output / "intermediate" / "ragflow_markdown_report.json").exists())
            self.assertEqual(
                "[]",
                (output / "intermediate" / "image_vision_results.json")
                .read_text(encoding="utf-8")
                .strip(),
            )
            self.assertEqual(
                "[]",
                (output / "intermediate" / "image_semantic_checks.json")
                .read_text(encoding="utf-8")
                .strip(),
            )
            self.assertEqual(
                "[]",
                (output / "intermediate" / "image_knowledge_blocks.json")
                .read_text(encoding="utf-8")
                .strip(),
            )
            self.assertNotIn(
                "> **图片知识库说明**", result.kb_markdown_path.read_text(encoding="utf-8")
            )
            self.assertIn(
                "10mm", (output / "intermediate" / "cleaned.md").read_text(encoding="utf-8")
            )
            self.assertTrue(result.markdown_path.exists())
            self.assertEqual(result.markdown_path.name, "sample.md")
            self.assertTrue(result.kb_markdown_path.exists())
            self.assertTrue(result.ragflow_markdown_path.exists())
            self.assertTrue(result.images_json_path.exists())
            self.assertTrue(result.chunks_json_path.exists())
            self.assertTrue(result.zip_path.exists())
            with zipfile.ZipFile(result.zip_path) as zf:
                names = set(zf.namelist())
            self.assertIn("output/sample.ragflow.md", names)
            self.assertIn("output/intermediate/ragflow_cleanup_report.json", names)
            self.assertIn("output/intermediate/ragflow_markdown_report.json", names)
            render_pages.assert_called_once()

    def test_convert_document_cleans_kb_before_ragflow_markdown(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.docx"
            source.write_bytes(b"docx")
            output = root / "output"
            normalized_docx = output / "intermediate" / "normalized.docx"

            def fake_normalize(input_file, intermediate_dir, create_pdf=True):
                intermediate_dir.mkdir(parents=True, exist_ok=True)
                normalized_docx.write_bytes(b"docx")
                return NormalizedDocument(input_file, normalized_docx, None)

            def fake_kb(output_dir, intermediate_dir, readme_markdown, document_meta, **kwargs):
                (output_dir / kwargs["kb_markdown_name"]).write_text(
                    "# sample\n\n## 参考规范\n\n## 排水要求\n\n"
                    "风管低处需设置排水点，排水点样式详见照片。\n",
                    encoding="utf-8",
                )
                (output_dir / "images.json").write_text("[]", encoding="utf-8")
                (output_dir / "chunks.json").write_text("[]", encoding="utf-8")
                (intermediate_dir / "assets_manifest.json").write_text("[]", encoding="utf-8")
                (intermediate_dir / "image_refs.json").write_text("[]", encoding="utf-8")
                (intermediate_dir / "image_vision_results.json").write_text("[]", encoding="utf-8")
                (intermediate_dir / "kb_quality_review.json").write_text("{}", encoding="utf-8")

            with (
                patch("docx_parser.pipeline.convert.normalize_input", side_effect=fake_normalize),
                patch("docx_parser.pipeline.convert.extract_with_pandoc", return_value=False),
                patch(
                    "docx_parser.pipeline.convert.extract_with_mammoth_fallback",
                    return_value="准备工作\n正文\n",
                ),
                patch(
                    "docx_parser.pipeline.convert.extract_docx_structure",
                    return_value={"paragraphs": [], "tables": []},
                ),
                patch("docx_parser.pipeline.convert.extract_docx_images", return_value=[]),
                patch(
                    "docx_parser.pipeline.convert.run_kb_enhancement_pipeline", side_effect=fake_kb
                ),
            ):
                result = convert_document(
                    input_file=source,
                    output_dir=output,
                    render_page_images=False,
                    keep_intermediate=True,
                )

            ragflow = result.ragflow_markdown_path.read_text(encoding="utf-8")
            self.assertNotIn("## 参考规范", ragflow)
            self.assertNotIn("详见照片", ragflow)
            self.assertIn("风管低处需设置排水点。", ragflow)
            cleanup_report = (output / "intermediate" / "ragflow_cleanup_report.json").read_text(
                encoding="utf-8"
            )
            self.assertIn("removed_sections", cleanup_report)
            self.assertIn("rewritten_expressions", cleanup_report)

    def test_convert_document_adds_parent_section_overview_before_layout_and_kb_steps(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.docx"
            source.write_bytes(b"docx")
            output = root / "output"
            normalized_docx = output / "intermediate" / "normalized.docx"
            captured = {}

            def fake_normalize(input_file, intermediate_dir, create_pdf=True):
                intermediate_dir.mkdir(parents=True, exist_ok=True)
                normalized_docx.write_bytes(b"docx")
                return NormalizedDocument(input_file, normalized_docx, None)

            def fake_kb(output_dir, intermediate_dir, readme_markdown, document_meta, **kwargs):
                captured["readme"] = readme_markdown
                captured["kwargs"] = kwargs
                (output_dir / kwargs["kb_markdown_name"]).write_text(
                    readme_markdown,
                    encoding="utf-8",
                )
                (output_dir / "images.json").write_text("[]", encoding="utf-8")
                (output_dir / "chunks.json").write_text("[]", encoding="utf-8")
                (intermediate_dir / "assets_manifest.json").write_text("[]", encoding="utf-8")
                (intermediate_dir / "image_refs.json").write_text("[]", encoding="utf-8")
                (intermediate_dir / "image_vision_results.json").write_text("[]", encoding="utf-8")
                (intermediate_dir / "kb_quality_review.json").write_text("{}", encoding="utf-8")

            with (
                patch("docx_parser.pipeline.convert.normalize_input", side_effect=fake_normalize),
                patch("docx_parser.pipeline.convert.extract_with_pandoc", return_value=False),
                patch(
                    "docx_parser.pipeline.convert.extract_with_mammoth_fallback",
                    return_value="作业要领及标准\n准备工作\n检查施工前准备\n领料清洗\n风管领料后进行清洗\n",
                ),
                patch(
                    "docx_parser.pipeline.convert.extract_docx_structure",
                    return_value={"paragraphs": [], "tables": []},
                ),
                patch("docx_parser.pipeline.convert.extract_docx_images", return_value=[]),
                patch(
                    "docx_parser.pipeline.convert.structure_to_markdown",
                    return_value=(
                        "# sample\n\n## 2. 作业要领及标准\n\n"
                        "### 2.1 准备工作\n\n检查施工前准备。\n\n"
                        "### 2.2 领料清洗\n\n风管领料后进行清洗。\n"
                    ),
                ),
                patch(
                    "docx_parser.pipeline.convert.run_kb_enhancement_pipeline", side_effect=fake_kb
                ),
            ):
                result = convert_document(
                    input_file=source,
                    output_dir=output,
                    render_page_images=False,
                    keep_intermediate=True,
                )

            readme = result.markdown_path.read_text(encoding="utf-8")
            self.assertIn("本章主要包括", readme)
            self.assertEqual(captured["readme"], readme)
            self.assertNotIn("vision_enabled", captured["kwargs"])
            self.assertEqual(captured["kwargs"]["kb_markdown_name"], "sample.kb.md")

    def test_convert_document_writes_llm_review_and_fixed_intermediates(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.docx"
            source.write_bytes(b"docx")
            output = root / "output"
            normalized_docx = output / "intermediate" / "normalized.docx"

            def fake_normalize(input_file, intermediate_dir, create_pdf=True):
                intermediate_dir.mkdir(parents=True, exist_ok=True)
                normalized_docx.write_bytes(b"docx")
                return NormalizedDocument(input_file, normalized_docx, None)

            llm_result = SimpleNamespace(
                markdown_output="# LLM 草稿\n\n## 正文\n\n内容\n",
                quality_review={
                    "passed": False,
                    "score": 82,
                    "summary": "需要局部修复",
                    "issues": [{"type": "missing_content", "severity": "medium"}],
                    "should_regenerate": False,
                    "regeneration_advice": "",
                },
                fixed_markdown_output=(
                    "# LLM 修复稿\n\n## 正文\n\n内容\n\n## 4. 安全提示\n\n佩戴安全帽\n"
                ),
                final_markdown="# LLM 修复稿\n\n## 正文\n\n内容\n\n## 4. 安全提示\n\n佩戴安全帽\n",
            )

            def fake_kb(
                output_dir,
                intermediate_dir,
                readme_markdown,
                document_meta,
                llm_enabled=False,
                **kwargs,
            ):
                self.assertNotIn("vision_enabled", kwargs)
                (output_dir / kwargs["kb_markdown_name"]).write_text(
                    readme_markdown,
                    encoding="utf-8",
                )
                (output_dir / "images.json").write_text("[]", encoding="utf-8")
                (output_dir / "chunks.json").write_text("[]", encoding="utf-8")
                (intermediate_dir / "assets_manifest.json").write_text("[]", encoding="utf-8")
                (intermediate_dir / "image_refs.json").write_text("[]", encoding="utf-8")
                (intermediate_dir / "image_vision_results.json").write_text("[]", encoding="utf-8")
                (intermediate_dir / "kb_quality_review.json").write_text("{}", encoding="utf-8")

            with (
                patch("docx_parser.pipeline.convert.normalize_input", side_effect=fake_normalize),
                patch("docx_parser.pipeline.convert.extract_with_pandoc", return_value=False),
                patch(
                    "docx_parser.pipeline.convert.extract_with_mammoth_fallback",
                    return_value="准备工作\n安全提示\n佩戴安全帽\n",
                ),
                patch(
                    "docx_parser.pipeline.convert.extract_docx_structure",
                    return_value={"paragraphs": [], "tables": []},
                ),
                patch("docx_parser.pipeline.convert.extract_docx_images", return_value=[]),
                patch(
                    "docx_parser.pipeline.convert.rewrite_with_llm_pipeline",
                    return_value=llm_result,
                ),
                patch(
                    "docx_parser.pipeline.convert.run_kb_enhancement_pipeline", side_effect=fake_kb
                ),
            ):
                result = convert_document(
                    input_file=source,
                    output_dir=output,
                    render_page_images=False,
                    keep_intermediate=True,
                    llm_rewrite=True,
                )

            self.assertIn(
                "# LLM 草稿", (output / "intermediate" / "rewritten.md").read_text(encoding="utf-8")
            )
            self.assertIn(
                "missing_content",
                (output / "intermediate" / "quality_review.json").read_text(encoding="utf-8"),
            )
            self.assertIn(
                "# LLM 修复稿",
                (output / "intermediate" / "fixed_rewritten.md").read_text(encoding="utf-8"),
            )
            self.assertIn("安全提示", result.markdown_path.read_text(encoding="utf-8"))
            self.assertTrue(result.kb_markdown_path.exists())
            self.assertTrue(result.ragflow_markdown_path.exists())
            self.assertTrue(result.images_json_path.exists())
            self.assertTrue(result.chunks_json_path.exists())

    def test_convert_document_continues_when_mupdf_structure_tree_render_fails(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.docx"
            source.write_bytes(b"docx")
            output = root / "output"
            normalized_docx = output / "intermediate" / "normalized.docx"
            normalized_pdf = output / "intermediate" / "normalized.pdf"

            def fake_normalize(input_file, intermediate_dir, create_pdf=True):
                intermediate_dir.mkdir(parents=True, exist_ok=True)
                normalized_docx.write_bytes(b"docx")
                normalized_pdf.write_bytes(b"%PDF")
                return NormalizedDocument(input_file, normalized_docx, normalized_pdf)

            with (
                patch("docx_parser.pipeline.convert.normalize_input", side_effect=fake_normalize),
                patch("docx_parser.pipeline.convert.extract_with_pandoc", return_value=False),
                patch(
                    "docx_parser.pipeline.convert.extract_with_mammoth_fallback",
                    return_value="准备工作\n正文\n",
                ),
                patch(
                    "docx_parser.pipeline.convert.extract_docx_structure",
                    return_value={"paragraphs": [], "tables": []},
                ),
                patch("docx_parser.pipeline.convert.extract_docx_images", return_value=[]),
                patch(
                    "docx_parser.pipeline.convert.render_pdf_pages",
                    side_effect=RuntimeError(
                        "MuPDF error: format error: No common ancestor in structure tree"
                    ),
                ),
            ):
                result = convert_document(
                    input_file=source,
                    output_dir=output,
                    render_page_images=True,
                    keep_intermediate=True,
                )

            self.assertTrue(result.markdown_path.exists())
            self.assertIn(
                "No common ancestor",
                (output / "intermediate" / "pages.json").read_text(encoding="utf-8"),
            )

    def test_convert_document_keeps_kb_artifacts_when_intermediate_removed(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "sample.docx"
            source.write_bytes(b"docx")
            output = root / "output"
            normalized_docx = output / "intermediate" / "normalized.docx"

            def fake_normalize(input_file, intermediate_dir, create_pdf=True):
                intermediate_dir.mkdir(parents=True, exist_ok=True)
                normalized_docx.write_bytes(b"docx")
                return NormalizedDocument(input_file, normalized_docx, None)

            with (
                patch("docx_parser.pipeline.convert.normalize_input", side_effect=fake_normalize),
                patch("docx_parser.pipeline.convert.extract_with_pandoc", return_value=False),
                patch(
                    "docx_parser.pipeline.convert.extract_with_mammoth_fallback",
                    return_value="准备工作\n正文\n",
                ),
                patch(
                    "docx_parser.pipeline.convert.extract_docx_structure",
                    return_value={"paragraphs": [], "tables": []},
                ),
                patch("docx_parser.pipeline.convert.extract_docx_images", return_value=[]),
            ):
                result = convert_document(
                    input_file=source,
                    output_dir=output,
                    render_page_images=False,
                    keep_intermediate=False,
                    no_llm=True,
                )

            self.assertTrue((output / "intermediate" / "ragflow_cleanup_report.json").exists())
            self.assertTrue((output / "intermediate" / "ragflow_markdown_report.json").exists())
            self.assertFalse((output / "intermediate" / "raw.md").exists())
            self.assertTrue(result.markdown_path.exists())
            self.assertTrue(result.kb_markdown_path.exists())
            self.assertTrue(result.ragflow_markdown_path.exists())
            self.assertTrue(result.images_json_path.exists())
            self.assertTrue(result.chunks_json_path.exists())
