import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from docx_parser.pipeline.converters.html_markdown import html_to_markdown
from docx_parser.pipeline.converters.image_extract import (
    normalize_asset_names,
    rewrite_markdown_image_paths,
)
from docx_parser.pipeline.processors.image_block_generator import build_image_knowledge_blocks
from docx_parser.pipeline.processors.image_candidate_builder import (
    build_image_processing_candidates,
)
from docx_parser.pipeline.processors.image_decision_engine import build_image_decisions
from docx_parser.pipeline.processors.image_semantic_checker import build_image_semantic_checks
from docx_parser.pipeline.processors.kb_enhancer import (
    build_image_ref_fallback_outputs,
    build_image_ref_parse_prompt,
    build_kb_enhancement_prompt,
    build_kb_fallback_outputs,
    build_text_chunks,
    enforce_kb_output_contract,
)
from docx_parser.pipeline.processors.kb_index_builder import build_kb_indexes
from docx_parser.pipeline.processors.kb_markdown_builder import build_kb_markdown
from docx_parser.pipeline.processors.kb_quality_checker import build_kb_quality_review_v2
from docx_parser.pipeline.processors.layout_context_mapper import build_layout_context_outputs
from docx_parser.pipeline.processors.llm_rewriter import (
    build_prompt,
    build_quality_review_prompt,
    build_repair_prompt,
    build_semantic_rewrite_prompt,
    load_llm_enabled,
    load_llm_settings,
    parse_quality_review_json,
    rewrite_with_llm,
)
from docx_parser.pipeline.processors.markdown_structure import (
    add_parent_section_overviews,
    build_markdown_structure_review,
    find_missing_parent_overviews,
    find_weak_parent_overviews,
    has_effective_parent_overview,
)
from docx_parser.pipeline.processors.structure_parser import parse_structure
from docx_parser.pipeline.processors.text_cleaner import clean_markdown
from docx_parser.pipeline.validators.markdown_validator import validate_markdown
from docx_parser.pipeline.writers.markdown_writer import build_readme
from docx_parser.pipeline.writers.zip_writer import zip_dir


class PipelineModulesTest(TestCase):
    def test_normalize_asset_names_renames_media_and_returns_manifest(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw_media = root / "raw" / "media"
            raw_media.mkdir(parents=True)
            (raw_media / "empty.png").write_bytes(b"")
            (raw_media / "image2.jpeg").write_bytes(b"two")
            (raw_media / "image1.png").write_bytes(b"one")
            assets_dir = root / "assets"

            manifest = normalize_asset_names(root / "raw", assets_dir)

            self.assertEqual(
                [item["path"] for item in manifest],
                [
                    "assets/figure-01.png",
                    "assets/figure-02.jpeg",
                ],
            )
            self.assertEqual((assets_dir / "figure-01.png").read_bytes(), b"one")
            self.assertEqual((assets_dir / "figure-02.jpeg").read_bytes(), b"two")

    def test_clean_markdown_removes_page_numbers_and_normalizes_units(self):
        raw = "机电安装工程作业指导书\n\n第 1 页 / 共 2 页\n\n尺寸 10 mm\n\n\n正文"

        cleaned = clean_markdown(raw, profile="job-guide")

        self.assertNotIn("第 1 页", cleaned)
        self.assertIn("10mm", cleaned)
        self.assertNotIn("\n\n\n", cleaned)

    def test_rewrite_markdown_image_paths_uses_asset_manifest(self):
        md = "![图](media/image1.png)\n\n![图2](media/image2.jpeg)"
        assets = [
            {"source": "media/image1.png", "path": "assets/figure-01.png"},
            {"source": "media/image2.jpeg", "path": "assets/figure-02.jpeg"},
        ]

        rewritten = rewrite_markdown_image_paths(md, assets)

        self.assertIn("](assets/figure-01.png)", rewritten)
        self.assertIn("](assets/figure-02.jpeg)", rewritten)

    def test_html_to_markdown_flattens_complex_tables_and_keeps_images(self):
        html = """
        <table>
          <tr><th colspan="2">作业流程</th></tr>
          <tr>
            <td><img src="media/image1.png" alt="图1" /></td>
            <td><p><strong>准备工作</strong></p><p>检查工具</p></td>
          </tr>
        </table>
        """

        markdown = html_to_markdown(html)

        self.assertNotIn("|", markdown)
        self.assertIn("](media/image1.png)", markdown)
        self.assertIn("准备工作", markdown)
        self.assertIn("检查工具", markdown)

    def test_parse_structure_builds_job_guide_sections(self):
        cleaned = "准备工作\n检查工具\n安全提示\n佩戴安全帽\n参考规范\nGB 123"

        structure = parse_structure(cleaned, title="测试文档", profile="job-guide")

        self.assertEqual(structure["title"], "测试文档")
        section_titles = [section["title"] for section in structure["sections"]]
        self.assertIn("1. 作业流程", section_titles)
        self.assertIn("4. 安全提示", section_titles)
        self.assertIn("6. 参考规范", section_titles)

    def test_llm_rewrite_returns_none_when_disabled(self):
        with patch.dict("os.environ", {}, clear=True):
            rewritten = rewrite_with_llm(
                cleaned_markdown="正文",
                assets=[],
                pages=[],
                title="测试",
                profile="job-guide",
                enabled=False,
            )

        self.assertIsNone(rewritten)

    def test_load_llm_enabled_defaults_to_false_and_accepts_true(self):
        with patch.dict("os.environ", {}, clear=True):
            self.assertFalse(load_llm_enabled(env_file=None))

        with patch.dict("os.environ", {"LLM_ENABLE": "True"}, clear=True):
            self.assertTrue(load_llm_enabled(env_file=None))

    def test_load_llm_enabled_rejects_invalid_value(self):
        with patch.dict("os.environ", {"LLM_ENABLE": "maybe"}, clear=True):
            with self.assertRaisesRegex(ValueError, "LLM_ENABLE"):
                load_llm_enabled(env_file=None)

    def test_load_llm_settings_uses_explicit_values_from_env_file(self):
        with TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            env_file.write_text(
                "LLM_ENABLE=True\n"
                "LLM_PROVIDER=deepseek\n"
                "LLM_BASE_URL=https://api.deepseek.com\n"
                "LLM_MODEL=deepseek-chat\n"
                "LLM_API_KEY=test-key\n",
                encoding="utf-8",
            )

            with patch.dict("os.environ", {}, clear=True):
                settings = load_llm_settings(env_file=env_file)

        self.assertEqual(settings.provider, "deepseek")
        self.assertEqual(settings.api_key, "test-key")
        self.assertEqual(settings.model, "deepseek-chat")
        self.assertEqual(settings.base_url, "https://api.deepseek.com")

    def test_load_llm_settings_prefers_process_environment_over_env_file(self):
        with TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            env_file.write_text(
                "LLM_ENABLE=True\n"
                "LLM_PROVIDER=deepseek\n"
                "LLM_API_KEY=file-key\n"
                "LLM_BASE_URL=https://api.deepseek.com\n"
                "LLM_MODEL=deepseek-chat\n",
                encoding="utf-8",
            )

            with patch.dict(
                "os.environ",
                {
                    "LLM_API_KEY": "env-key",
                    "LLM_BASE_URL": "https://llm.example.test/v1",
                    "LLM_MODEL": "env-model",
                },
                clear=True,
            ):
                settings = load_llm_settings(env_file=env_file)

        self.assertEqual(settings.api_key, "env-key")
        self.assertEqual(settings.model, "env-model")
        self.assertEqual(settings.base_url, "https://llm.example.test/v1")

    def test_load_llm_settings_requires_base_url_model_and_api_key(self):
        missing_cases = [
            {"LLM_ENABLE": "True", "LLM_MODEL": "model", "LLM_API_KEY": "key"},
            {
                "LLM_ENABLE": "True",
                "LLM_PROVIDER": "deepseek",
                "LLM_MODEL": "model",
                "LLM_API_KEY": "key",
            },
            {
                "LLM_ENABLE": "True",
                "LLM_PROVIDER": "deepseek",
                "LLM_BASE_URL": "https://llm.example.test/v1",
                "LLM_API_KEY": "key",
            },
            {
                "LLM_ENABLE": "True",
                "LLM_PROVIDER": "deepseek",
                "LLM_BASE_URL": "https://llm.example.test/v1",
                "LLM_MODEL": "model",
            },
            {
                "LLM_ENABLE": "True",
                "LLM_PROVIDER": "deepseek",
                "LLM_BASE_URL": "",
                "LLM_MODEL": "model",
                "LLM_API_KEY": "key",
            },
        ]

        for env in missing_cases:
            with self.subTest(env=env):
                with patch.dict("os.environ", env, clear=True):
                    with self.assertRaisesRegex(
                        ValueError, "LLM_PROVIDER、LLM_BASE_URL、LLM_MODEL、LLM_API_KEY"
                    ):
                        load_llm_settings(env_file=None)

    def test_load_llm_settings_only_supports_deepseek_provider(self):
        with patch.dict(
            "os.environ",
            {
                "LLM_ENABLE": "True",
                "LLM_PROVIDER": "custom",
                "LLM_BASE_URL": "https://llm.example.test/v1",
                "LLM_MODEL": "model",
                "LLM_API_KEY": "key",
            },
            clear=True,
        ):
            with self.assertRaisesRegex(ValueError, "仅支持 deepseek"):
                load_llm_settings(env_file=None)

    def test_rewrite_with_llm_uses_openai_sdk_client(self):
        rewrite_response = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="# 测试\n\n## 正文\n\n内容"))]
        )
        review_response = SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=(
                            '{"passed": true, "score": 95, "summary": "ok", '
                            '"issues": [], "should_regenerate": false, '
                            '"regeneration_advice": ""}'
                        )
                    )
                )
            ]
        )
        with (
            patch.dict(
                "os.environ",
                {
                    "LLM_ENABLE": "True",
                    "LLM_PROVIDER": "deepseek",
                    "LLM_BASE_URL": "https://api.deepseek.com",
                    "LLM_MODEL": "deepseek-chat",
                    "LLM_API_KEY": "test-key",
                },
                clear=True,
            ),
            patch("docx_parser.pipeline.processors.llm_rewriter.OpenAI") as openai_cls,
        ):
            openai_cls.return_value.chat.completions.create.side_effect = [
                rewrite_response,
                review_response,
            ]

            rewritten = rewrite_with_llm(
                cleaned_markdown="准备工作\n正文",
                assets=[],
                pages=[],
                title="测试",
                profile="job-guide",
                enabled=True,
            )

        openai_cls.assert_called_once_with(api_key="test-key", base_url="https://api.deepseek.com")
        create_calls = openai_cls.return_value.chat.completions.create.call_args_list
        self.assertEqual(len(create_calls), 2)
        self.assertEqual(create_calls[0].kwargs["model"], "deepseek-chat")
        self.assertEqual(create_calls[0].kwargs["temperature"], 0.2)
        self.assertEqual(create_calls[0].kwargs["messages"][0]["role"], "system")
        self.assertIn("清洗后的正文文本", create_calls[0].kwargs["messages"][1]["content"])
        self.assertIn("准备工作", create_calls[0].kwargs["messages"][1]["content"])
        self.assertEqual(create_calls[1].kwargs["response_format"], {"type": "json_object"})
        self.assertIn("已生成的 Markdown 草稿", create_calls[1].kwargs["messages"][1]["content"])
        self.assertEqual(rewritten, "# 测试\n\n## 正文\n\n内容\n")

    def test_rewrite_with_llm_repairs_when_quality_review_has_issues(self):
        rewrite_response = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="# 测试\n\n## 正文\n\n内容"))]
        )
        review_response = SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content=(
                            '{"passed": true, "score": 82, "summary": "有小问题", '
                            '"issues": [{"type": "bad_structure", "severity": "medium", '
                            '"description": "缺少安全提示", "evidence": "原文有安全提示", '
                            '"suggestion": "补回章节"}], "should_regenerate": false, '
                            '"regeneration_advice": ""}'
                        )
                    )
                )
            ]
        )
        repair_response = SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content="# 测试\n\n## 正文\n\n内容\n\n## 4. 安全提示\n\n佩戴安全帽"
                    )
                )
            ]
        )
        with (
            patch.dict(
                "os.environ",
                {
                    "LLM_ENABLE": "True",
                    "LLM_PROVIDER": "deepseek",
                    "LLM_BASE_URL": "https://api.deepseek.com",
                    "LLM_MODEL": "deepseek-chat",
                    "LLM_API_KEY": "test-key",
                },
                clear=True,
            ),
            patch("docx_parser.pipeline.processors.llm_rewriter.OpenAI") as openai_cls,
        ):
            openai_cls.return_value.chat.completions.create.side_effect = [
                rewrite_response,
                review_response,
                repair_response,
            ]

            rewritten = rewrite_with_llm(
                cleaned_markdown="准备工作\n安全提示\n佩戴安全帽",
                assets=[],
                pages=[],
                title="测试",
                profile="job-guide",
                enabled=True,
            )

        create_calls = openai_cls.return_value.chat.completions.create.call_args_list
        self.assertEqual(len(create_calls), 3)
        self.assertIn("质量审查结果", create_calls[2].kwargs["messages"][1]["content"])
        self.assertIn("bad_structure", create_calls[2].kwargs["messages"][1]["content"])
        self.assertEqual(rewritten, "# 测试\n\n## 正文\n\n内容\n\n## 4. 安全提示\n\n佩戴安全帽\n")

    def test_rewrite_with_llm_wraps_sdk_errors_without_leaking_secret(self):
        with (
            patch.dict(
                "os.environ",
                {
                    "LLM_ENABLE": "True",
                    "LLM_PROVIDER": "deepseek",
                    "LLM_BASE_URL": "https://api.deepseek.com",
                    "LLM_MODEL": "deepseek-chat",
                    "LLM_API_KEY": "test-key",
                },
                clear=True,
            ),
            patch("docx_parser.pipeline.processors.llm_rewriter.OpenAI") as openai_cls,
        ):
            openai_cls.return_value.chat.completions.create.side_effect = Exception("boom")

            with self.assertRaisesRegex(RuntimeError, "LLM 重组失败") as ctx:
                rewrite_with_llm(
                    cleaned_markdown="正文",
                    assets=[],
                    pages=[],
                    title="测试",
                    profile="job-guide",
                    enabled=True,
                )

        self.assertNotIn("test-key", str(ctx.exception))

    def test_build_prompt_defines_markdown_output_contract(self):
        prompt = build_prompt(
            cleaned_markdown="准备工作\n尺寸 500mm\nGB50243-2016",
            assets=[{"id": "figure-01", "path": "assets/figure-01.png"}],
            pages=[{"page": 1, "path": "assets/page-01.png"}],
            title="测试文档",
            profile="job-guide",
        )

        self.assertIn('必须以一级标题 "# 测试文档" 开头', prompt)
        self.assertIn("只输出 Markdown 正文", prompt)
        self.assertIn("不要使用代码围栏", prompt)
        self.assertIn("只能引用 assets manifest 中存在的 path", prompt)
        self.assertIn("不要生成“附录：原始页面预览”", prompt)
        self.assertIn("不要生成“附录：提取图片”", prompt)
        self.assertIn("不得编造原文不存在的技术要求", prompt)
        self.assertIn("assets/figure-01.png", prompt)

    def test_build_three_stage_prompts_define_contracts(self):
        semantic_prompt = build_semantic_rewrite_prompt(
            document_meta={"title": "测试文档", "profile": "job-guide"},
            cleaned_text="准备工作\n尺寸 500mm",
            figures_manifest=[{"path": "assets/figure-01.png"}],
            pages_manifest=[{"page": 1, "path": "assets/page-01.png"}],
        )
        review_prompt = build_quality_review_prompt(
            document_meta={"title": "测试文档", "profile": "job-guide"},
            cleaned_text="准备工作\n尺寸 500mm",
            figures_manifest=[],
            pages_manifest=[],
            markdown_output="# 测试文档\n\n## 正文",
        )
        repair_prompt = build_repair_prompt(
            cleaned_text="准备工作\n尺寸 500mm",
            figures_manifest=[],
            pages_manifest=[],
            markdown_output="# 测试文档\n\n## 正文",
            quality_review_json={"passed": False, "issues": [{"type": "missing_content"}]},
        )

        self.assertNotIn("{{document_meta}}", semantic_prompt)
        self.assertNotIn("{{cleaned_text}}", semantic_prompt)
        self.assertIn("assets/figure-01.png", semantic_prompt)
        self.assertIn("请只输出 JSON", review_prompt)
        self.assertIn("质量审查结果", repair_prompt)
        self.assertIn("missing_content", repair_prompt)
        self.assertIn("父级章节概览规则", semantic_prompt)
        self.assertIn("missing_parent_section_overview", review_prompt)
        self.assertIn("weak_parent_section_overview", repair_prompt)

    def test_parent_section_overview_detector_reports_missing_and_ignores_code_blocks(self):
        markdown = (
            "# 标题\n\n"
            "## 2. 作业要领及标准\n\n"
            "```python\n"
            "# 这不是 Markdown 标题\n"
            "print('hello')\n"
            "```\n\n"
            "### 2.1 准备工作\n\n"
            "正文 A\n\n"
            "### 2.2 领料清洗\n\n"
            "正文 B\n"
        )

        missing = find_missing_parent_overviews(markdown)

        self.assertEqual(len(missing), 1)
        self.assertEqual(missing[0]["section_title"], "2. 作业要领及标准")
        self.assertEqual(missing[0]["section_path"], "标题 / 2. 作业要领及标准")

    def test_parent_section_overview_detector_accepts_effective_overview_and_flags_weak(self):
        effective = (
            "本章说明螺旋风管安装过程中的准备、清洗、下料、翻边、支架和连接等作业要求，"
            "用于归纳主要施工内容和质量控制要点。"
        )
        markdown = f"# 标题\n\n## 2. 作业要领及标准\n\n{effective}\n\n### 2.1 准备工作\n\n正文\n"
        weak = "# 标题\n\n## 2. 作业要领及标准\n\n本节介绍相关内容。\n\n### 2.1 准备工作\n\n正文\n"

        self.assertTrue(has_effective_parent_overview(effective))
        self.assertEqual(find_missing_parent_overviews(markdown), [])
        self.assertEqual(find_weak_parent_overviews(markdown), [])
        self.assertEqual(
            find_weak_parent_overviews(weak)[0]["type"], "weak_parent_section_overview"
        )

    def test_add_parent_section_overviews_inserts_conservative_summary_before_child_heading(self):
        markdown = (
            "# 标题\n\n"
            "## 2. 作业要领及标准\n\n"
            "### 2.1 准备工作\n\n"
            "检查施工前准备。\n\n"
            "### 2.2 领料清洗\n\n"
            "风管领料后进行清洗。\n"
        )

        updated, review = add_parent_section_overviews(markdown)

        self.assertIn("本章主要包括准备工作、领料清洗等内容", updated)
        self.assertLess(updated.index("本章主要包括"), updated.index("### 2.1 准备工作"))
        self.assertEqual(review["statistics"]["inserted_parent_overviews"], 1)
        self.assertEqual(find_missing_parent_overviews(updated), [])

    def test_markdown_structure_review_reports_missing_and_weak_overviews(self):
        markdown = "# 标题\n\n## 父级\n\n本节介绍相关内容。\n\n### 子级\n\n正文\n"

        review = build_markdown_structure_review(markdown)

        self.assertFalse(review["passed"])
        self.assertEqual(review["statistics"]["weak_parent_overviews"], 1)
        self.assertEqual(review["issues"][0]["type"], "weak_parent_section_overview")

    def test_parse_quality_review_json_extracts_object_from_wrapped_response(self):
        raw = """
        下面是审查结果：
        ```json
        {
          "passed": true,
          "score": 92,
          "summary": "可用",
          "issues": [],
          "should_regenerate": false,
          "regeneration_advice": ""
        }
        ```
        """

        review = parse_quality_review_json(raw)

        self.assertTrue(review["passed"])
        self.assertEqual(review["issues"], [])

    def test_build_readme_uses_rewritten_body_and_removes_page_appendix(self):
        readme = build_readme(
            body_markdown="# 标题\n\n## 正文\n\n内容",
            source_name="source.docs",
            assets=[],
            pages=[{"page": 1, "path": "assets/page-01.png"}],
            title="标题",
        )

        self.assertEqual(readme.count("# 标题"), 1)
        self.assertIn("> 来源文件：`source.docs`", readme)
        self.assertNotIn("## 附录：原始页面预览", readme)
        self.assertNotIn("assets/page-01.png", readme)

    def test_build_readme_adds_asset_appendix_when_body_has_no_image_refs(self):
        readme = build_readme(
            body_markdown="# 标题\n\n## 正文\n\n内容",
            source_name="source.docx",
            assets=[{"id": "figure-01", "path": "assets/figure-01.png"}],
            pages=[],
            title="标题",
        )

        self.assertIn("## 附录：提取图片", readme)
        self.assertIn("![figure-01](assets/figure-01.png)", readme)

    def test_validator_reports_missing_image_paths(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / "assets").mkdir()
            (out / "sample.md").write_text(
                "# 标题\n\n## 正文\n\n![x](assets/missing.png)", encoding="utf-8"
            )

            with self.assertRaises(FileNotFoundError):
                validate_markdown(out, markdown_name="sample.md", require_pages=False)

    def test_validator_ignores_documentation_image_placeholder(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / "assets").mkdir()
            (out / "sample.md").write_text(
                "# 标题\n\n## 正文\n\n图片语法示例：**![描述](path)**",
                encoding="utf-8",
            )

            validate_markdown(out, markdown_name="sample.md", require_pages=False)

    def test_zip_dir_contains_product_files_and_excludes_intermediate(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            (out / "assets").mkdir(parents=True)
            (out / "intermediate").mkdir()
            (out / "README.md").write_text("# 标题\n", encoding="utf-8")
            (out / "README.kb.md").write_text("# 标题\n", encoding="utf-8")
            (out / "README.ragflow.md").write_text("# 标题\n", encoding="utf-8")
            (out / "images.json").write_text("[]", encoding="utf-8")
            (out / "chunks.json").write_text("[]", encoding="utf-8")
            (out / "assets" / "figure-01.png").write_bytes(b"img")
            (out / "intermediate" / "raw.md").write_text("raw", encoding="utf-8")
            (out / "intermediate" / "ragflow_markdown_report.json").write_text(
                "{}", encoding="utf-8"
            )

            zip_path = zip_dir(out, out.with_suffix(".zip"))

            with zipfile.ZipFile(zip_path) as zf:
                names = set(zf.namelist())

            self.assertIn("out/README.md", names)
            self.assertIn("out/README.kb.md", names)
            self.assertIn("out/README.ragflow.md", names)
            self.assertIn("out/images.json", names)
            self.assertIn("out/chunks.json", names)
            self.assertIn("out/assets/figure-01.png", names)
            self.assertIn("out/intermediate/raw.md", names)
            self.assertIn("out/intermediate/ragflow_markdown_report.json", names)

    def test_kb_prompts_replace_all_placeholders(self):
        ref_prompt = build_image_ref_parse_prompt(
            document_meta={"doc_id": "DOC-1", "title": "测试"},
            readme_markdown="# 测试\n\n![图](assets/figure-01.png)",
            assets_file_list=["assets/figure-01.png"],
            optional_file_metadata=[{"path": "assets/figure-01.png", "width": 10}],
        )
        kb_prompt = build_kb_enhancement_prompt(
            document_meta={"doc_id": "DOC-1", "title": "测试"},
            readme_markdown="# 测试\n\n![图](assets/figure-01.png)",
            assets_manifest=[{"path": "assets/figure-01.png"}],
            image_refs=[{"path": "assets/figure-01.png"}],
            image_validation={"broken_refs": []},
            image_vision_results=[],
        )

        self.assertNotIn("{{", ref_prompt)
        self.assertNotIn("{{", kb_prompt)
        self.assertIn("assets/figure-01.png", ref_prompt)
        self.assertIn("assets/figure-01.png", kb_prompt)

    def test_build_kb_fallback_outputs_creates_parseable_artifacts(self):
        readme = "# 标题\n\n## 正文\n\n内容\n\n![图](assets/figure-01.png)\n"

        fallback = build_kb_fallback_outputs(
            document_meta={"doc_id": "DOC-1", "title": "标题"},
            readme_markdown=readme,
            assets_manifest=[{"path": "assets/figure-01.png", "image_id": "figure-01"}],
            image_refs=[
                {
                    "ref_id": "img-ref-001",
                    "path": "assets/figure-01.png",
                    "normalized_path": "assets/figure-01.png",
                    "image_id": "figure-01",
                    "alt": "图",
                    "caption": "图",
                    "section_path": "正文",
                    "markdown_line": 5,
                    "is_appendix": False,
                    "is_page_backup": False,
                    "issues": [],
                }
            ],
            reason="LLM 未启用",
        )

        self.assertNotIn("![图](assets/figure-01.png)", fallback["readme_kb_markdown"])
        self.assertIn("## 正文", fallback["readme_kb_markdown"])
        self.assertEqual(fallback["images_json"][0]["path"], "assets/figure-01.png")
        self.assertEqual(fallback["images_json"][0]["references"][0]["ref_id"], "img-ref-001")
        self.assertFalse(fallback["kb_quality_review"]["passed"])
        self.assertIn("LLM 未启用", fallback["kb_quality_review"]["summary"])

    def test_build_image_ref_fallback_outputs_reports_step_8_1_statistics(self):
        readme = (
            "# 标题\n\n## 正文\n\n![图1](assets/figure-01.png)\n\n"
            '<img src="assets/figure-02.png" alt="图2" />\n'
        )

        outputs = build_image_ref_fallback_outputs(
            document_meta={"doc_id": "DOC-1"},
            readme_markdown=readme,
            assets_file_list=["assets/figure-01.png", "assets/figure-02.png", "assets/page-01.png"],
            optional_file_metadata=[
                {"path": "assets/figure-01.png", "width": 20, "height": 10, "sha256": "abc"}
            ],
        )

        report = outputs["image_ref_parse_report"]
        self.assertEqual(report["statistics"]["total_assets"], 3)
        self.assertEqual(report["statistics"]["total_image_refs"], 2)
        self.assertEqual(report["statistics"]["page_backup_assets"], 1)
        self.assertEqual(report["statistics"]["page_backup_refs"], 0)
        self.assertEqual(outputs["assets_manifest"][0]["width"], 20)
        self.assertEqual(
            outputs["image_refs"][1]["markdown_raw"], '<img src="assets/figure-02.png" alt="图2" />'
        )
        self.assertIn("unused_images", outputs["image_validation"])

    def test_layout_context_mapper_builds_fallback_context_and_report(self):
        readme = "# 标题\n\n## 风管安装\n\n图3 承插连接\n\n![图片](assets/figure-03.png)\n"

        outputs = build_layout_context_outputs(
            readme_markdown=readme,
            assets_manifest=[
                {
                    "path": "assets/figure-03.png",
                    "image_id": "figure-03",
                    "source": "word/media/image3.png",
                },
                {"path": "assets/page-01.png", "image_id": "page-01", "is_page_backup": True},
            ],
            raw_docx={"tables": []},
        )

        context = outputs["source_image_context_map"][0]
        self.assertEqual(context["asset_id"], "figure-03")
        self.assertEqual(context["source_media"], "word/media/image3.png")
        self.assertEqual(context["nearby_caption"], "图3 承插连接")
        self.assertEqual(context["label_number"], "3")
        self.assertEqual(context["possible_related_sections"], ["标题 / 风管安装"])
        self.assertIn("page_bbox_unavailable", context["issues"])
        self.assertEqual(outputs["layout_context_report"]["statistics"]["total_assets"], 2)

    def test_image_refs_merge_source_context_without_deriving_label_from_filename(self):
        readme = "# 标题\n\n## 风管安装\n\n![图片](assets/figure-03.png)\n"

        outputs = build_image_ref_fallback_outputs(
            document_meta={"doc_id": "DOC-1"},
            readme_markdown=readme,
            assets_file_list=["assets/figure-03.png"],
            source_image_context_map=[
                {
                    "asset_id": "figure-03",
                    "path": "assets/figure-03.png",
                    "filename": "figure-03.png",
                    "source_media": "word/media/image3.png",
                    "source_page": None,
                    "source_column_role": "图片/作业流程列",
                    "nearby_caption": "图7 承插连接",
                    "label_type": "figure",
                    "label_number": "7",
                    "nearby_raw_text": "采用承插连接时，先确认承插方式。",
                    "possible_related_sections": ["风管安装 / 承插连接"],
                    "layout_confidence": 0.82,
                    "issues": [],
                }
            ],
        )

        ref = outputs["image_refs"][0]
        self.assertEqual(ref["image_id"], "figure-03")
        self.assertEqual(ref["label_number"], "7")
        self.assertEqual(ref["source_context"]["source_media"], "word/media/image3.png")
        self.assertIn("docx_layout", ref["context_sources"])
        self.assertGreater(ref["context_confidence"], 0.8)

    def test_kb_fallback_keeps_duplicate_references_separate_and_flags_mismatch(self):
        readme = (
            "# 标题\n\n"
            "## 支架安装\n\n![图1 支架](assets/figure-01.png)\n\n"
            "## 检查要领\n\n![图7 接水袋](assets/figure-01.png)\n"
        )
        image_refs = [
            {
                "ref_id": "img-ref-001",
                "path": "assets/figure-01.png",
                "normalized_path": "assets/figure-01.png",
                "image_id": "figure-01",
                "alt": "图1 支架",
                "caption": "图1 支架",
                "section_path": "支架安装",
                "markdown_line": 5,
                "is_appendix": False,
                "is_page_backup": False,
                "issues": [],
            },
            {
                "ref_id": "img-ref-002",
                "path": "assets/figure-01.png",
                "normalized_path": "assets/figure-01.png",
                "image_id": "figure-01",
                "alt": "图7 接水袋",
                "caption": "图7 接水袋",
                "section_path": "检查要领",
                "markdown_line": 9,
                "is_appendix": False,
                "is_page_backup": False,
                "needs_human_review": True,
                "issues": [{"type": "possible_mismatch", "message": "同一图片被用于不同业务语境"}],
            },
        ]

        fallback = build_kb_fallback_outputs(
            document_meta={"doc_id": "DOC-1"},
            readme_markdown=readme,
            assets_manifest=[{"path": "assets/figure-01.png", "image_id": "figure-01"}],
            image_refs=image_refs,
            reason="LLM 未启用",
        )

        references = fallback["images_json"][0]["references"]
        self.assertEqual([ref["ref_id"] for ref in references], ["img-ref-001", "img-ref-002"])
        self.assertFalse(references[1]["should_vectorize"])
        self.assertTrue(references[1]["needs_human_review"])
        self.assertIn("图片引用异常", fallback["readme_kb_markdown"])
        self.assertEqual(fallback["kb_quality_review"]["statistics"]["needs_human_review"], 1)

    def test_build_text_chunks_splits_markdown_sections(self):
        chunks = build_text_chunks(
            document_meta={"doc_id": "DOC-1"},
            readme_kb_markdown="# 标题\n\n## 第一节\n\n内容一\n\n## 第二节\n\n内容二",
        )

        self.assertEqual([chunk["section_title"] for chunk in chunks], ["标题", "第一节", "第二节"])
        self.assertEqual(chunks[0]["doc_id"], "DOC-1")

    def test_build_text_chunks_adds_section_path_and_image_refs(self):
        chunks = build_text_chunks(
            document_meta={"doc_id": "DOC-1"},
            readme_kb_markdown=(
                "# 标题\n\n## 支架安装\n\n![图1](assets/figure-01.png)\n\n"
                "> **图片知识库说明**\n>\n> 支架示意\n"
            ),
            image_references=[
                {
                    "ref_id": "img-ref-001",
                    "image_id": "figure-01",
                    "path": "assets/figure-01.png",
                    "caption": "图1",
                    "section_path": "标题 / 支架安装",
                    "should_vectorize": True,
                    "needs_human_review": False,
                }
            ],
        )

        section_chunk = chunks[1]
        self.assertEqual(section_chunk["section_path"], "标题 / 支架安装")
        self.assertEqual(section_chunk["chunk_type"], "section_with_images")
        self.assertEqual(section_chunk["image_refs"][0]["ref_id"], "img-ref-001")

    def test_kb_contract_recomputes_readme_lines_and_merges_vision_results(self):
        readme = (
            "# 标题\n\n"
            "## 文档信息\n\n"
            "| 字段 | 内容 |\n"
            "|---|---|\n"
            "| 编号 | DOC-1 |\n\n"
            "## 正文\n\n"
            "正文内容\n\n"
            "![现场照片](assets/figure-01.png)\n\n"
            "## 下一节\n\n"
            "后续内容\n"
        )

        outputs = enforce_kb_output_contract(
            document_meta={"doc_id": "DOC-1"},
            readme_markdown=readme,
            parse_outputs={
                "assets_manifest": [
                    {
                        "path": "assets/figure-01.png",
                        "image_id": "figure-01",
                        "filename": "figure-01.png",
                    }
                ],
                "image_refs": [
                    {
                        "ref_id": "img-ref-001",
                        "path": "assets/figure-01.png",
                        "normalized_path": "assets/figure-01.png",
                        "image_id": "figure-01",
                        "alt": "现场照片",
                        "caption": "现场照片",
                        "section_path": "文档信息",
                        "markdown_line": 3,
                        "is_appendix": False,
                        "is_page_backup": False,
                        "issues": [],
                    }
                ],
                "image_validation": {},
            },
            kb_outputs={"images_json": [], "kb_quality_review": {}},
            image_vision_results=[
                {
                    "path": "assets/figure-01.png",
                    "visual_summary": "图片展示施工现场的安装成品。",
                    "ocr_text": "安装完成",
                    "detected_objects": ["施工现场", "安装成品"],
                    "confidence": 0.88,
                }
            ],
        )

        kb_lines = outputs["readme_kb_markdown"].splitlines()
        next_heading_line = kb_lines.index("## 下一节")
        self.assertIn("正文内容", outputs["readme_kb_markdown"])
        self.assertNotIn("![现场照片](assets/figure-01.png)", outputs["readme_kb_markdown"])
        self.assertLess(kb_lines.index("正文内容"), next_heading_line)
        self.assertNotIn("> **图片知识库说明**", outputs["readme_kb_markdown"])
        image = outputs["images_json"][0]
        reference = image["references"][0]
        self.assertNotEqual(reference["markdown_line"], 3)
        self.assertEqual(reference["section_path"], "标题 / 正文")
        self.assertEqual(image["description"], "")
        self.assertEqual(image["ocr_text"], "")
        self.assertEqual(image["keywords"], [])
        self.assertEqual(image["confidence"], 0)

    def test_kb_contract_classifies_images_and_does_not_vectorize_unknown(self):
        readme = (
            "# 标题\n\n"
            "## 正文\n\n"
            "![企业logo](assets/logo.png)\n\n"
            "![现场照片](assets/figure-01.jpg)\n\n"
            "![工具设备照片](assets/figure-02.jpg)\n\n"
            "![未知图片](assets/figure-03.png)\n\n"
            "![页面备份](assets/page-01.png)\n"
        )
        assets = [
            {"path": "assets/logo.png", "image_id": "logo", "filename": "logo.png"},
            {"path": "assets/figure-01.jpg", "image_id": "figure-01", "filename": "figure-01.jpg"},
            {"path": "assets/figure-02.jpg", "image_id": "figure-02", "filename": "figure-02.jpg"},
            {"path": "assets/figure-03.png", "image_id": "figure-03", "filename": "figure-03.png"},
            {
                "path": "assets/page-01.png",
                "image_id": "page-01",
                "filename": "page-01.png",
                "is_page_backup": True,
            },
        ]
        parse_outputs = build_image_ref_fallback_outputs(
            document_meta={"doc_id": "DOC-1"},
            readme_markdown=readme,
            assets_file_list=[item["path"] for item in assets],
            optional_file_metadata=assets,
        )

        outputs = enforce_kb_output_contract(
            document_meta={"doc_id": "DOC-1"},
            readme_markdown=readme,
            parse_outputs=parse_outputs,
            kb_outputs={"images_json": [], "kb_quality_review": {}},
            image_vision_results=[],
        )

        images_by_path = {image["path"]: image for image in outputs["images_json"]}
        self.assertEqual(images_by_path["assets/logo.png"]["type"], "ignore")
        self.assertFalse(images_by_path["assets/logo.png"]["should_vectorize"])
        self.assertEqual(images_by_path["assets/page-01.png"]["type"], "page_backup")
        self.assertFalse(images_by_path["assets/page-01.png"]["should_vectorize"])
        self.assertEqual(images_by_path["assets/figure-01.jpg"]["type"], "photo")
        self.assertFalse(images_by_path["assets/figure-01.jpg"]["should_vectorize"])
        self.assertEqual(images_by_path["assets/figure-02.jpg"]["type"], "photo")
        self.assertFalse(images_by_path["assets/figure-02.jpg"]["should_vectorize"])
        self.assertEqual(images_by_path["assets/figure-03.png"]["type"], "unknown")
        self.assertFalse(images_by_path["assets/figure-03.png"]["should_vectorize"])

    def test_kb_contract_ignores_vision_payload_and_keeps_conservative_image_index(self):
        readme = (
            "# 标题\n\n## 正文\n\n![风管安装照片](assets/figure-01.png)\n\n"
            "![未知业务图](assets/figure-02.png)\n"
        )
        parse_outputs = build_image_ref_fallback_outputs(
            document_meta={"doc_id": "DOC-1"},
            readme_markdown=readme,
            assets_file_list=["assets/figure-01.png", "assets/figure-02.png"],
            optional_file_metadata=[
                {"path": "assets/figure-01.png", "filename": "figure-01.png"},
                {"path": "assets/figure-02.png", "filename": "figure-02.png"},
            ],
        )

        outputs = enforce_kb_output_contract(
            document_meta={"doc_id": "DOC-1"},
            readme_markdown=readme,
            parse_outputs=parse_outputs,
            kb_outputs={"images_json": [], "kb_quality_review": {}},
            image_vision_results=[
                {
                    "path": "assets/figure-01.png",
                    "visual_summary": "图片展示现场风管安装成品。",
                    "ocr_text": ["风管", "安装"],
                    "detected_objects": ["风管", "吊架"],
                    "confidence": 0.91,
                }
            ],
        )

        images_by_path = {image["path"]: image for image in outputs["images_json"]}
        self.assertEqual(images_by_path["assets/figure-01.png"]["type"], "photo")
        self.assertEqual(images_by_path["assets/figure-01.png"]["ocr_text"], "")
        self.assertFalse(images_by_path["assets/figure-01.png"]["should_vectorize"])
        self.assertEqual(
            images_by_path["assets/figure-01.png"]["references"][0]["caption"], "风管安装照片"
        )
        self.assertEqual(
            images_by_path["assets/figure-01.png"]["references"][0]["section_path"], "标题 / 正文"
        )
        self.assertEqual(images_by_path["assets/figure-02.png"]["type"], "unknown")
        self.assertFalse(outputs["kb_quality_review"]["passed"])
        issue_types = [issue["type"] for issue in outputs["kb_quality_review"]["issues"]]
        self.assertIn("unknown_business_image", issue_types)

    def test_kb_contract_ignores_vision_payload_when_classifying_images(self):
        readme = "# 标题\n\n## 正文\n\n![工具设备照片](assets/figure-01.png)\n"
        parse_outputs = build_image_ref_fallback_outputs(
            document_meta={"doc_id": "DOC-1"},
            readme_markdown=readme,
            assets_file_list=["assets/figure-01.png"],
            optional_file_metadata=[{"path": "assets/figure-01.png", "filename": "figure-01.png"}],
        )

        outputs = enforce_kb_output_contract(
            document_meta={"doc_id": "DOC-1"},
            readme_markdown=readme,
            parse_outputs=parse_outputs,
            kb_outputs={"images_json": [], "kb_quality_review": {}},
            image_vision_results=[
                {
                    "path": "assets/figure-01.png",
                    "visual_summary": "公司Logo，包含工程技术公司名称。",
                    "ocr_text": ["BOTH", "ENGINEERING TECHNOLOGY"],
                    "detected_objects": ["logo", "text_element"],
                    "confidence": 1.0,
                }
            ],
        )

        image = outputs["images_json"][0]
        self.assertEqual(image["type"], "photo")
        self.assertFalse(image["should_vectorize"])
        self.assertFalse(image["references"][0]["should_vectorize"])

    def test_image_candidate_builder_filters_page_backup_and_flags_appendix(self):
        refs = [
            {
                "ref_id": "img-ref-001",
                "path": "assets/figure-01.png",
                "normalized_path": "assets/figure-01.png",
                "section_path": "风管连接",
                "is_appendix": False,
                "is_page_backup": False,
            },
            {
                "ref_id": "img-ref-002",
                "path": "assets/page-01.png",
                "normalized_path": "assets/page-01.png",
                "section_path": "附录：原始页面预览",
                "is_appendix": True,
                "is_page_backup": True,
            },
            {
                "ref_id": "img-ref-003",
                "path": "assets/figure-02.png",
                "normalized_path": "assets/figure-02.png",
                "section_path": "附录：提取图片",
                "is_appendix": True,
                "is_page_backup": False,
            },
        ]

        candidates = build_image_processing_candidates(
            assets_manifest=[],
            image_refs=refs,
            image_validation={"suspicious_refs": [{"ref_id": "img-ref-003"}]},
        )

        by_ref = {item["ref_id"]: item for item in candidates}
        self.assertTrue(by_ref["img-ref-001"]["should_process_vision"])
        self.assertFalse(by_ref["img-ref-002"]["should_process_vision"])
        self.assertEqual(by_ref["img-ref-002"]["type_hint"], "page_backup")
        self.assertTrue(by_ref["img-ref-003"]["initial_needs_human_review"])

    def test_decision_engine_blocks_mismatch_and_keeps_matching_table_unvectorized(self):
        image_refs = [
            {
                "ref_id": "img-ref-001",
                "path": "assets/figure-01.png",
                "normalized_path": "assets/figure-01.png",
                "section_path": "风管连接",
                "is_appendix": False,
                "is_page_backup": False,
                "exists_in_assets": True,
            },
            {
                "ref_id": "img-ref-002",
                "path": "assets/figure-02.png",
                "normalized_path": "assets/figure-02.png",
                "section_path": "材料规格",
                "is_appendix": False,
                "is_page_backup": False,
                "exists_in_assets": True,
            },
            {
                "ref_id": "img-ref-003",
                "path": "assets/page-01.png",
                "normalized_path": "assets/page-01.png",
                "section_path": "附录：原始页面预览",
                "is_appendix": True,
                "is_page_backup": True,
                "exists_in_assets": True,
            },
        ]
        candidates = [
            {
                "ref_id": "img-ref-001",
                "path": "assets/figure-01.png",
                "type_hint": "",
                "initial_needs_human_review": False,
                "initial_issues": [],
            },
            {
                "ref_id": "img-ref-002",
                "path": "assets/figure-02.png",
                "type_hint": "table",
                "initial_needs_human_review": False,
                "initial_issues": [],
            },
            {
                "ref_id": "img-ref-003",
                "path": "assets/page-01.png",
                "type_hint": "page_backup",
                "initial_needs_human_review": False,
                "initial_issues": [],
            },
        ]
        vision = [
            {
                "path": "assets/figure-01.png",
                "visual_summary": "图片展示一瓶洗洁精产品标签。",
                "suggested_type": "photo",
            },
            {
                "path": "assets/figure-02.png",
                "visual_summary": "材料规格表截图。",
                "suggested_type": "table",
                "ocr_text": "材料 规格",
            },
        ]
        semantic = [
            {
                "ref_id": "img-ref-001",
                "path": "assets/figure-01.png",
                "semantic_match": False,
                "mismatch_type": "image_section_mismatch",
                "reason": "洗洁精标签与风管连接章节不匹配。",
                "needs_human_review": True,
            },
            {
                "ref_id": "img-ref-002",
                "path": "assets/figure-02.png",
                "semantic_match": True,
                "mismatch_type": "none",
                "reason": "",
                "needs_human_review": False,
            },
        ]

        decisions = build_image_decisions(
            image_refs=image_refs,
            image_validation={"broken_refs": [], "suspicious_refs": []},
            image_processing_candidates=candidates,
            image_vision_results=vision,
            image_semantic_checks=semantic,
        )

        by_ref = {item["ref_id"]: item for item in decisions}
        self.assertFalse(by_ref["img-ref-001"]["should_vectorize"])
        self.assertTrue(by_ref["img-ref-001"]["needs_human_review"])
        self.assertEqual(by_ref["img-ref-001"]["block_type"], "exception")
        self.assertEqual(by_ref["img-ref-002"]["final_type"], "table")
        self.assertFalse(by_ref["img-ref-002"]["should_vectorize"])
        self.assertEqual(by_ref["img-ref-002"]["block_type"], "none")
        self.assertEqual(by_ref["img-ref-003"]["final_type"], "page_backup")
        self.assertFalse(by_ref["img-ref-003"]["should_vectorize"])
        self.assertEqual(by_ref["img-ref-003"]["block_type"], "none")

    def test_blocks_markdown_indexes_and_quality_keep_reference_level_decisions(self):
        readme = (
            "# 标题\n\n"
            "## 风管连接\n\n![图1](assets/figure-01.png)\n\n"
            "## 材料规格\n\n![表1](assets/figure-02.png)\n"
        )
        refs = [
            {
                "ref_id": "img-ref-001",
                "path": "assets/figure-01.png",
                "normalized_path": "assets/figure-01.png",
                "image_id": "figure-01",
                "alt": "图1",
                "caption": "图1",
                "section_path": "标题 / 风管连接",
                "markdown_line": 5,
                "markdown_raw": "![图1](assets/figure-01.png)",
            },
            {
                "ref_id": "img-ref-002",
                "path": "assets/figure-02.png",
                "normalized_path": "assets/figure-02.png",
                "image_id": "figure-02",
                "alt": "表1",
                "caption": "表1",
                "section_path": "标题 / 材料规格",
                "markdown_line": 9,
                "markdown_raw": "![表1](assets/figure-02.png)",
            },
        ]
        vision = [
            {
                "path": "assets/figure-01.png",
                "visual_summary": "图片展示一瓶洗洁精产品标签。",
                "detected_objects": ["洗洁精"],
                "suggested_type": "photo",
                "ocr_text": "品牌\n净含量",
            },
            {
                "path": "assets/figure-02.png",
                "visual_summary": "图片为材料规格表。",
                "detected_objects": ["材料规格表"],
                "suggested_type": "table",
                "ocr_text": "规格",
            },
        ]
        decisions = [
            {
                "ref_id": "img-ref-001",
                "path": "assets/figure-01.png",
                "final_type": "photo",
                "should_vectorize": False,
                "needs_human_review": True,
                "block_type": "exception",
                "semantic_match": False,
                "issues": [
                    {
                        "type": "image_section_mismatch",
                        "message": "洗洁精标签与风管连接章节不匹配。",
                    }
                ],
            },
            {
                "ref_id": "img-ref-002",
                "path": "assets/figure-02.png",
                "final_type": "table",
                "should_vectorize": False,
                "needs_human_review": False,
                "block_type": "none",
                "semantic_match": True,
                "issues": [],
            },
        ]

        blocks = build_image_knowledge_blocks(refs, vision, decisions)
        kb_markdown = build_kb_markdown(readme, refs, decisions, blocks)
        indexes = build_kb_indexes(
            document_meta={"doc_id": "DOC-1"},
            readme_kb_markdown=kb_markdown,
            image_refs=refs,
            image_vision_results=vision,
            image_decisions=decisions,
            image_knowledge_blocks=blocks,
        )
        review = build_kb_quality_review_v2(
            readme_kb_markdown=kb_markdown,
            images_json=indexes["images_json"],
            chunks_json=indexes["chunks_json"],
            image_validation={"broken_refs": []},
            image_decisions=decisions,
            assets_manifest=[{"path": "assets/figure-01.png"}, {"path": "assets/figure-02.png"}],
        )

        self.assertIn("> **图片引用异常**", kb_markdown)
        self.assertNotIn("![图1](assets/figure-01.png)", kb_markdown)
        self.assertNotIn("![表1](assets/figure-02.png)", kb_markdown)
        self.assertNotIn("> **图片知识库说明**", kb_markdown)
        self.assertNotIn("品牌\n净含量", kb_markdown)
        images_by_path = {image["path"]: image for image in indexes["images_json"]}
        self.assertEqual(
            images_by_path["assets/figure-01.png"]["references"][0]["should_vectorize"], False
        )
        self.assertEqual(
            images_by_path["assets/figure-02.png"]["references"][0]["should_vectorize"], False
        )
        all_ref_ids = {
            ref["ref_id"] for image in indexes["images_json"] for ref in image["references"]
        }
        chunk_ref_ids = {
            ref["ref_id"] for chunk in indexes["chunks_json"] for ref in chunk["image_refs"]
        }
        self.assertTrue(chunk_ref_ids.issubset(all_ref_ids))
        self.assertFalse(review["passed"])
        self.assertTrue(review["manual_review_required"])
        self.assertEqual(review["statistics"]["needs_human_review_refs"], 1)

    def test_semantic_checker_uses_business_keywords_for_match_and_conflict(self):
        refs = [
            {
                "ref_id": "img-ref-007",
                "path": "assets/figure-07.png",
                "normalized_path": "assets/figure-07.png",
                "alt": "图3",
                "caption": "图3",
                "section_path": "1.5 风管连接",
                "nearby_text": "采用承插连接时，自攻螺丝或拉铆钉固定，连接处设置密封条。",
                "is_appendix": False,
            },
            {
                "ref_id": "img-ref-008",
                "path": "assets/figure-08.png",
                "normalized_path": "assets/figure-08.png",
                "alt": "表1",
                "caption": "表1. 法兰垫料选用",
                "section_path": "1.5 风管连接",
                "nearby_text": "法兰垫料按表1选用。",
                "is_appendix": False,
            },
            {
                "ref_id": "img-ref-011",
                "path": "assets/figure-11.png",
                "normalized_path": "assets/figure-11.png",
                "alt": "图6. 接水袋置于法兰下方",
                "caption": "图6. 接水袋置于法兰下方",
                "section_path": "3. 检查要领及标准",
                "nearby_text": "各处法兰处悬挂大号接水袋，灌水检查漏水。",
                "is_appendix": False,
            },
        ]
        vision = [
            {
                "path": "assets/figure-07.png",
                "visual_summary": "螺旋风管承插连接节点工程示意图，展示连接管和密封结构。",
                "ocr_text": "承插连接 连接管 自攻螺丝 拉铆钉 密封条",
                "detected_objects": ["螺旋风管", "承插连接", "连接节点", "连接管"],
                "suggested_type": "diagram",
                "confidence": 0.9,
            },
            {
                "path": "assets/figure-08.png",
                "visual_summary": "表格展示不同尺寸风管对应吊式支架、抱箍、扁铁规格。",
                "ocr_text": "风管尺寸 吊式支架 抱箍 扁铁 规格",
                "detected_objects": ["吊式支架", "抱箍", "扁铁", "风管尺寸"],
                "suggested_type": "table",
                "confidence": 0.9,
            },
            {
                "path": "assets/figure-11.png",
                "visual_summary": "图片展示垫料材质及厚度表。",
                "ocr_text": "一般空调系统 排烟系统 化工系统 垫料材质 厚度",
                "detected_objects": ["垫料", "材质", "厚度", "空调系统", "排烟系统"],
                "suggested_type": "table",
                "confidence": 0.9,
            },
        ]

        checks = build_image_semantic_checks(refs, {}, vision, [])
        by_ref = {item["ref_id"]: item for item in checks}

        self.assertTrue(by_ref["img-ref-007"]["semantic_match"])
        self.assertEqual(by_ref["img-ref-007"]["mismatch_type"], "none")
        self.assertIn("承插连接", by_ref["img-ref-007"]["keyword_overlap"])
        self.assertFalse(by_ref["img-ref-008"]["semantic_match"])
        self.assertEqual(by_ref["img-ref-008"]["mismatch_type"], "image_caption_mismatch")
        self.assertIn("法兰垫料选用", by_ref["img-ref-008"]["expected_topic"])
        self.assertIn("支架规格", by_ref["img-ref-008"]["actual_topic"])
        self.assertTrue(by_ref["img-ref-008"]["keyword_conflicts"])
        self.assertFalse(by_ref["img-ref-011"]["semantic_match"])
        self.assertEqual(by_ref["img-ref-011"]["mismatch_type"], "image_caption_mismatch")
        self.assertIn("接水袋", by_ref["img-ref-011"]["expected_topic"])
        self.assertIn("垫料", by_ref["img-ref-011"]["actual_topic"])

    def test_decision_engine_blocks_non_none_mismatch_and_human_review(self):
        refs = [
            {
                "ref_id": "img-ref-001",
                "path": "assets/figure-01.png",
                "normalized_path": "assets/figure-01.png",
                "section_path": "风管连接",
                "exists_in_assets": True,
            }
        ]
        decisions = build_image_decisions(
            image_refs=refs,
            image_validation={"broken_refs": [], "suspicious_refs": []},
            image_processing_candidates=[
                {
                    "ref_id": "img-ref-001",
                    "path": "assets/figure-01.png",
                    "type_hint": "",
                    "initial_needs_human_review": False,
                    "initial_issues": [],
                }
            ],
            image_vision_results=[
                {
                    "path": "assets/figure-01.png",
                    "visual_summary": "示意图",
                    "suggested_type": "diagram",
                }
            ],
            image_semantic_checks=[
                {
                    "ref_id": "img-ref-001",
                    "semantic_match": True,
                    "mismatch_type": "image_caption_mismatch",
                    "reason": "标题冲突",
                    "needs_human_review": False,
                }
            ],
        )

        self.assertFalse(decisions[0]["should_vectorize"])
        self.assertTrue(decisions[0]["needs_human_review"])
        self.assertEqual(decisions[0]["block_type"], "exception")

    def test_kb_markdown_inserts_block_after_caption_line(self):
        readme = "# 标题\n\n## 风管连接\n\n![图1](assets/figure-01.png)\n图1\n\n正文继续\n"
        refs = [
            {
                "ref_id": "img-ref-001",
                "path": "assets/figure-01.png",
                "normalized_path": "assets/figure-01.png",
                "alt": "图1",
                "caption": "图1",
                "markdown_raw": "![图1](assets/figure-01.png)",
            }
        ]

        kb_markdown = build_kb_markdown(
            readme,
            refs,
            [{"ref_id": "img-ref-001", "block_type": "exception"}],
            [{"ref_id": "img-ref-001", "markdown": "> **图片引用异常**"}],
        )

        self.assertNotIn("![图1](assets/figure-01.png)", kb_markdown)
        self.assertIn("图1\n\n> **图片引用异常**", kb_markdown)

    def test_kb_markdown_removes_markdown_and_html_image_refs(self):
        readme = (
            "# 标题\n\n"
            "正文 ![FRP风管三通照片](assets/figure-02.jpeg)\n\n"
            '<img src="assets/figure-01.png" alt="Logo" />\n\n'
            "结尾\n"
        )

        kb_markdown = build_kb_markdown(readme, [], [], [])

        self.assertNotIn("![FRP风管三通照片](assets/figure-02.jpeg)", kb_markdown)
        self.assertNotIn("<img", kb_markdown)
        self.assertNotIn("assets/figure-01.png", kb_markdown)
        self.assertIn("正文", kb_markdown)
        self.assertIn("结尾", kb_markdown)

    def test_kb_indexes_include_unreferenced_page_backup_assets(self):
        indexes = build_kb_indexes(
            document_meta={"doc_id": "DOC-1"},
            readme_kb_markdown="# 标题\n",
            image_refs=[
                {
                    "ref_id": "img-ref-001",
                    "path": "assets/figure-01.png",
                    "normalized_path": "assets/figure-01.png",
                    "image_id": "figure-01",
                }
            ],
            image_vision_results=[],
            image_decisions=[
                {
                    "ref_id": "img-ref-001",
                    "path": "assets/figure-01.png",
                    "final_type": "diagram",
                    "should_vectorize": False,
                    "needs_human_review": True,
                    "block_type": "exception",
                    "issues": [],
                }
            ],
            image_knowledge_blocks=[],
            assets_manifest=[
                {
                    "path": "assets/figure-01.png",
                    "image_id": "figure-01",
                    "filename": "figure-01.png",
                },
                {
                    "path": "assets/page-01.png",
                    "image_id": "page-01",
                    "filename": "page-01.png",
                    "is_page_backup": True,
                },
            ],
        )

        images_by_path = {image["path"]: image for image in indexes["images_json"]}
        self.assertEqual(len(indexes["images_json"]), 2)
        self.assertEqual(images_by_path["assets/page-01.png"]["final_type"], "page_backup")
        self.assertFalse(images_by_path["assets/page-01.png"]["should_vectorize"])
        self.assertEqual(images_by_path["assets/page-01.png"]["references"], [])

    def test_quality_review_fails_low_score_or_high_manual_review_ratio(self):
        review = build_kb_quality_review_v2(
            readme_kb_markdown="# 标题\n",
            images_json=[
                {
                    "path": "assets/figure-01.png",
                    "final_type": "diagram",
                    "should_vectorize": False,
                    "references": [
                        {
                            "ref_id": "img-ref-001",
                            "should_vectorize": False,
                            "needs_human_review": True,
                        }
                    ],
                },
                {
                    "path": "assets/figure-02.png",
                    "final_type": "diagram",
                    "should_vectorize": False,
                    "references": [
                        {
                            "ref_id": "img-ref-002",
                            "should_vectorize": False,
                            "needs_human_review": False,
                        }
                    ],
                },
            ],
            chunks_json=[],
            image_validation={"broken_refs": []},
            image_decisions=[
                {
                    "ref_id": "img-ref-001",
                    "path": "assets/figure-01.png",
                    "final_type": "diagram",
                    "should_vectorize": False,
                    "needs_human_review": True,
                    "block_type": "exception",
                    "semantic_match": False,
                    "issues": [{"type": "image_caption_mismatch", "message": "错配"}],
                },
                {
                    "ref_id": "img-ref-002",
                    "path": "assets/figure-02.png",
                    "final_type": "diagram",
                    "should_vectorize": False,
                    "needs_human_review": False,
                    "block_type": "none",
                    "semantic_match": True,
                    "issues": [],
                },
            ],
            assets_manifest=[
                {"path": "assets/page-01.png", "is_page_backup": True},
                {"path": "assets/figure-01.png"},
                {"path": "assets/figure-02.png"},
            ],
        )

        self.assertFalse(review["passed"])
        self.assertTrue(review["manual_review_required"])
        self.assertEqual(review["statistics"]["page_backup_images"], 1)

    def test_quality_review_rejects_vectorized_table_without_ocr(self):
        review = build_kb_quality_review_v2(
            readme_kb_markdown="# 标题\n\n![表1](assets/figure-01.png)\n\n> **图片知识库说明**\n",
            images_json=[
                {
                    "path": "assets/figure-01.png",
                    "final_type": "table",
                    "should_vectorize": True,
                    "references": [
                        {
                            "ref_id": "img-ref-001",
                            "description": "表格截图",
                            "should_vectorize": True,
                            "needs_human_review": False,
                            "block_type": "knowledge",
                        }
                    ],
                }
            ],
            chunks_json=[],
            image_validation={"broken_refs": []},
            image_decisions=[
                {
                    "ref_id": "img-ref-001",
                    "path": "assets/figure-01.png",
                    "final_type": "table",
                    "should_vectorize": True,
                    "needs_human_review": False,
                    "block_type": "knowledge",
                    "semantic_match": True,
                    "issues": [],
                }
            ],
            assets_manifest=[{"path": "assets/figure-01.png"}],
        )

        self.assertFalse(review["passed"])
        self.assertIn("missing_ocr_for_table", [issue["type"] for issue in review["issues"]])
        self.assertEqual(review["statistics"]["table_images"], 1)
        self.assertEqual(review["statistics"]["table_ocr_chunks"], 0)

    def test_quality_review_reports_parent_section_overview_issues_and_statistics(self):
        review = build_kb_quality_review_v2(
            readme_kb_markdown="# 标题\n\n## 父级\n\n### 子级\n\n正文\n",
            images_json=[],
            chunks_json=[
                {
                    "chunk_id": "chunk-overview-001",
                    "chunk_type": "section_overview",
                    "section_title": "父级",
                    "section_path": "标题 / 父级",
                    "content": "",
                    "image_refs": [],
                }
            ],
            image_validation={"broken_refs": []},
            image_decisions=[],
            assets_manifest=[],
        )

        issue_types = [issue["type"] for issue in review["issues"]]
        self.assertFalse(review["passed"])
        self.assertIn("missing_parent_section_overview", issue_types)
        self.assertIn("empty_section_overview_chunk", issue_types)
        self.assertEqual(review["statistics"]["section_overview_chunks"], 1)
        self.assertEqual(review["statistics"]["missing_parent_overviews"], 1)

    def test_image_block_generator_skips_knowledge_blocks_in_conservative_mode(self):
        blocks = build_image_knowledge_blocks(
            image_refs=[
                {"ref_id": "img-ref-001", "path": "assets/figure-01.png", "section_path": "正文"}
            ],
            image_vision_results=[
                {
                    "path": "assets/figure-01.png",
                    "visual_summary": "翻边机作业区域。",
                    "detected_objects": [
                        {"object": "翻边机", "description": "设备"},
                        {"name": "手轮"},
                    ],
                }
            ],
            image_decisions=[
                {
                    "ref_id": "img-ref-001",
                    "path": "assets/figure-01.png",
                    "final_type": "photo",
                    "should_vectorize": True,
                    "needs_human_review": False,
                    "block_type": "knowledge",
                }
            ],
        )

        self.assertEqual(blocks[0]["block_type"], "none")
        self.assertEqual(blocks[0]["markdown"], "")

    def test_image_ref_parser_binds_previous_caption_without_stealing_next_caption(self):
        readme = (
            "# 标题\n\n"
            "## 支架安装\n\n"
            "图1 支架安装示意\n\n"
            "![支架安装示意](assets/figure-09.png)\n\n"
            "图2 小型二次配风管支架示意\n\n"
            "![小型二次配风管支架示意](assets/figure-10.png)\n"
        )

        outputs = build_image_ref_fallback_outputs(
            document_meta={"doc_id": "DOC-1"},
            readme_markdown=readme,
            assets_file_list=["assets/figure-09.png", "assets/figure-10.png"],
        )

        refs_by_path = {ref["normalized_path"]: ref for ref in outputs["image_refs"]}
        self.assertEqual(refs_by_path["assets/figure-09.png"]["caption"], "支架安装示意")
        self.assertEqual(refs_by_path["assets/figure-09.png"]["caption_position"], "alt")
        self.assertNotEqual(
            refs_by_path["assets/figure-09.png"]["caption"], "图2 小型二次配风管支架示意"
        )
        self.assertEqual(refs_by_path["assets/figure-10.png"]["caption"], "小型二次配风管支架示意")
        self.assertEqual(refs_by_path["assets/figure-10.png"]["caption_position"], "alt")

    def test_image_ref_parser_does_not_bind_next_pre_caption_to_weak_alt_image(self):
        readme = (
            "# 标题\n\n"
            "![图片](assets/figure-07.png)\n"
            "![图片](assets/figure-08.png)\n"
            "图1\n"
            "![图片](assets/figure-09.png)\n"
        )

        outputs = build_image_ref_fallback_outputs(
            document_meta={"doc_id": "DOC-1"},
            readme_markdown=readme,
            assets_file_list=[
                "assets/figure-07.png",
                "assets/figure-08.png",
                "assets/figure-09.png",
            ],
        )

        refs_by_path = {ref["normalized_path"]: ref for ref in outputs["image_refs"]}
        self.assertNotEqual(refs_by_path["assets/figure-07.png"]["caption"], "图1")
        self.assertNotEqual(refs_by_path["assets/figure-08.png"]["caption"], "图1")
        self.assertEqual(refs_by_path["assets/figure-09.png"]["caption"], "图1")
        self.assertEqual(refs_by_path["assets/figure-09.png"]["caption_position"], "before")

    def test_expected_semantics_use_bound_caption_not_polluted_nearby_text(self):
        refs = [
            {
                "ref_id": "img-ref-003",
                "path": "assets/figure-11.png",
                "normalized_path": "assets/figure-11.png",
                "alt": "承插连接示意",
                "caption": "图3 承插连接示意",
                "caption_position": "before",
                "caption_source": "previous_short_line",
                "label_type": "figure",
                "label_number": "3",
                "section_path": "1.5 风管连接",
                "nearby_text": (
                    "图1 支架安装示意 图2 小型二次配风管支架示意 "
                    "图3 承插连接示意 表1 法兰垫料选用表 图4 法兰螺栓拧紧顺序示意"
                ),
                "is_appendix": False,
            }
        ]
        checks = build_image_semantic_checks(
            refs,
            {},
            [
                {
                    "path": "assets/figure-11.png",
                    "visual_summary": "螺旋风管承插连接节点工程示意图。",
                    "ocr_text": "承插连接 连接管",
                    "detected_objects": ["承插连接", "螺旋风管"],
                    "suggested_type": "diagram",
                    "confidence": 0.9,
                }
            ],
            [],
        )

        check = checks[0]
        self.assertEqual(check["expected_source"], "caption")
        self.assertIn("承插", check["expected_topic"])
        self.assertIn("承插连接", check["expected_keywords"])
        self.assertNotIn("法兰垫料选用", check["expected_keywords"])
        self.assertNotIn("接水袋", check["expected_keywords"])
        self.assertTrue(check["semantic_match"])

    def test_semantic_checker_uses_source_context_when_markdown_caption_is_weak(self):
        checks = build_image_semantic_checks(
            [
                {
                    "ref_id": "img-ref-003",
                    "path": "assets/figure-03.png",
                    "normalized_path": "assets/figure-03.png",
                    "alt": "图片",
                    "caption": "图片",
                    "section_path": "风管安装",
                    "nearby_text": "",
                    "is_appendix": False,
                    "source_context": {
                        "nearby_caption": "图3 承插连接",
                        "nearby_raw_text": "采用承插连接时，自攻螺丝或拉铆钉固定。",
                        "layout_confidence": 0.82,
                    },
                }
            ],
            {},
            [
                {
                    "path": "assets/figure-03.png",
                    "visual_summary": "螺旋风管承插连接节点工程示意图。",
                    "ocr_text": "承插连接 自攻螺丝 拉铆钉",
                    "detected_objects": ["承插连接", "螺旋风管"],
                    "suggested_type": "diagram",
                    "confidence": 0.9,
                }
            ],
            [],
        )

        self.assertEqual(checks[0]["expected_source"], "source_layout")
        self.assertTrue(checks[0]["semantic_match"])
        self.assertIn("vision_vs_source_layout", checks[0]["match_basis"])

    def test_decision_engine_does_not_ignore_business_table_even_if_candidate_hint_ignore(self):
        decisions = build_image_decisions(
            image_refs=[
                {
                    "ref_id": "img-ref-008",
                    "path": "assets/figure-08.png",
                    "normalized_path": "assets/figure-08.png",
                    "alt": "表1",
                    "caption": "表1 法兰垫料选用表",
                    "section_path": "风管连接",
                    "exists_in_assets": True,
                }
            ],
            image_validation={"broken_refs": [], "suspicious_refs": []},
            image_processing_candidates=[
                {
                    "ref_id": "img-ref-008",
                    "path": "assets/figure-08.png",
                    "type_hint": "ignore",
                    "initial_needs_human_review": False,
                    "initial_issues": [],
                }
            ],
            image_vision_results=[
                {
                    "path": "assets/figure-08.png",
                    "visual_summary": "表格展示吊式支架、抱箍、扁铁规格。",
                    "ocr_text": "风管尺寸 吊式支架 抱箍 扁铁 规格",
                    "detected_objects": ["吊式支架", "抱箍", "扁铁"],
                    "suggested_type": "table",
                }
            ],
            image_semantic_checks=[
                {
                    "ref_id": "img-ref-008",
                    "semantic_match": False,
                    "mismatch_type": "image_caption_mismatch",
                    "reason": "法兰垫料与支架规格冲突",
                    "needs_human_review": True,
                }
            ],
        )

        self.assertEqual(decisions[0]["final_type"], "table")
        self.assertFalse(decisions[0]["should_vectorize"])
        self.assertTrue(decisions[0]["needs_human_review"])
        self.assertEqual(decisions[0]["block_type"], "exception")

    def test_decision_engine_blocks_table_without_ocr(self):
        decisions = build_image_decisions(
            image_refs=[
                {
                    "ref_id": "img-ref-008",
                    "path": "assets/figure-08.png",
                    "normalized_path": "assets/figure-08.png",
                    "alt": "表1 法兰垫料选用表",
                    "caption": "表1 法兰垫料选用表",
                    "section_path": "风管连接",
                    "exists_in_assets": True,
                }
            ],
            image_validation={"broken_refs": [], "suspicious_refs": []},
            image_processing_candidates=[
                {
                    "ref_id": "img-ref-008",
                    "path": "assets/figure-08.png",
                    "type_hint": "table",
                    "initial_needs_human_review": False,
                    "initial_issues": [],
                }
            ],
            image_vision_results=[
                {
                    "path": "assets/figure-08.png",
                    "visual_summary": "表格截图。",
                    "suggested_type": "table",
                    "ocr_text": "",
                    "ocr_confidence": 0,
                }
            ],
            image_semantic_checks=[
                {
                    "ref_id": "img-ref-008",
                    "semantic_match": True,
                    "mismatch_type": "none",
                    "needs_human_review": False,
                }
            ],
        )

        self.assertEqual(decisions[0]["final_type"], "table")
        self.assertFalse(decisions[0]["should_vectorize"])
        self.assertFalse(decisions[0]["needs_human_review"])
        self.assertEqual(decisions[0]["block_type"], "none")
        self.assertNotIn(
            "missing_ocr_for_table", [issue["type"] for issue in decisions[0]["issues"]]
        )

    def test_kb_indexes_emit_v3_chunk_types_and_reference_context(self):
        readme = (
            "# 标题\n\n"
            "## 2. 作业要领及标准\n\n"
            "本章说明螺旋风管安装过程中的准备、清洗、下料、翻边、支架和连接等作业要求。\n\n"
            "### 2.1 准备工作\n\n"
            "## 正文\n\n"
            "正文内容\n\n"
            "![图1](assets/figure-01.png)\n\n"
            "![表1](assets/figure-02.png)\n"
        )
        refs = [
            {
                "ref_id": "img-ref-001",
                "path": "assets/figure-01.png",
                "normalized_path": "assets/figure-01.png",
                "image_id": "figure-01",
                "alt": "图1",
                "caption": "图1",
                "section_path": "标题 / 正文",
                "markdown_line": 7,
                "source_context": {
                    "source_page": 2,
                    "source_column_role": "图片列",
                    "layout_confidence": 0.8,
                },
            },
            {
                "ref_id": "img-ref-002",
                "path": "assets/figure-02.png",
                "normalized_path": "assets/figure-02.png",
                "image_id": "figure-02",
                "alt": "表1",
                "caption": "表1",
                "section_path": "标题 / 正文",
                "markdown_line": 12,
                "source_context": {"source_page": 3, "layout_confidence": 0.75},
            },
        ]
        indexes = build_kb_indexes(
            document_meta={"doc_id": "DOC-1"},
            readme_kb_markdown=readme,
            image_refs=refs,
            image_vision_results=[
                {
                    "path": "assets/figure-01.png",
                    "visual_summary": "承插连接示意。",
                    "suggested_type": "diagram",
                    "ocr_text": "",
                },
                {
                    "path": "assets/figure-02.png",
                    "visual_summary": "法兰垫料选用表。",
                    "suggested_type": "table",
                    "ocr_text": "系统 垫料 厚度",
                    "ocr_confidence": 0.82,
                },
            ],
            image_decisions=[
                {
                    "ref_id": "img-ref-001",
                    "path": "assets/figure-01.png",
                    "final_type": "diagram",
                    "should_vectorize": False,
                    "needs_human_review": False,
                    "block_type": "none",
                    "issues": [],
                },
                {
                    "ref_id": "img-ref-002",
                    "path": "assets/figure-02.png",
                    "final_type": "table",
                    "should_vectorize": False,
                    "needs_human_review": False,
                    "block_type": "none",
                    "issues": [],
                },
            ],
            image_knowledge_blocks=[],
            assets_manifest=[
                {
                    "path": "assets/figure-01.png",
                    "image_id": "figure-01",
                    "filename": "figure-01.png",
                },
                {
                    "path": "assets/figure-02.png",
                    "image_id": "figure-02",
                    "filename": "figure-02.png",
                },
                {
                    "path": "assets/page-01.png",
                    "image_id": "page-01",
                    "filename": "page-01.png",
                    "is_page_backup": True,
                },
            ],
        )

        image = {item["path"]: item for item in indexes["images_json"]}["assets/figure-01.png"]
        self.assertIn("source_context", image["references"][0])
        self.assertFalse(image["should_vectorize"])
        chunk_types = {chunk["chunk_type"] for chunk in indexes["chunks_json"]}
        self.assertIn("section_text", chunk_types)
        self.assertIn("section_overview", chunk_types)
        self.assertNotIn("image_semantic", chunk_types)
        self.assertNotIn("table_ocr", chunk_types)
        self.assertIn("page_trace", chunk_types)
        overview_chunks = [
            chunk for chunk in indexes["chunks_json"] if chunk["chunk_type"] == "section_overview"
        ]
        self.assertTrue(overview_chunks[0]["should_vectorize"])
        self.assertEqual(overview_chunks[0]["image_refs"], [])
