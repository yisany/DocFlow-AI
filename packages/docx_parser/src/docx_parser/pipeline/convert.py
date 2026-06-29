from __future__ import annotations

import json
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

from docx_parser.pipeline.converters.image_extract import (
    extract_docx_images,
    normalize_asset_names,
    rewrite_markdown_image_paths,
)
from docx_parser.pipeline.converters.office_convert import SUPPORTED_INPUTS, normalize_input
from docx_parser.pipeline.converters.page_render import render_pdf_pages
from docx_parser.pipeline.converters.text_extract import (
    extract_docx_structure,
    extract_with_mammoth_fallback,
    extract_with_pandoc,
)
from docx_parser.pipeline.processors.kb_enhancer import run_kb_enhancement_pipeline
from docx_parser.pipeline.processors.layout_context_mapper import build_layout_context_outputs
from docx_parser.pipeline.processors.llm_rewriter import rewrite_with_llm_pipeline
from docx_parser.pipeline.processors.markdown_structure import add_parent_section_overviews
from docx_parser.pipeline.processors.profiles import get_profile_processor
from docx_parser.pipeline.processors.ragflow_cleanup import cleanup_empty_sections_from_file
from docx_parser.pipeline.processors.ragflow_markdown_builder import (
    build_ragflow_markdown_from_file,
)
from docx_parser.pipeline.processors.structure_parser import structure_to_markdown
from docx_parser.pipeline.processors.text_cleaner import clean_markdown
from docx_parser.pipeline.validators.markdown_validator import validate_json_file, validate_markdown
from docx_parser.pipeline.writers.markdown_writer import build_readme
from docx_parser.pipeline.writers.zip_writer import zip_dir


@dataclass
class ConvertResult:
    """记录一次转换完成后交付给调用方的主要产物路径。"""

    markdown_path: Path
    assets_dir: Path
    kb_markdown_path: Path
    images_json_path: Path
    chunks_json_path: Path
    zip_path: Path | None = None
    ragflow_markdown_path: Path | None = None
    ragflow_report_path: Path | None = None
    ragflow_cleanup_report_path: Path | None = None


def print_step(step_no: object, title: str, detail: str | None = None) -> None:
    """按统一格式打印运行步骤，方便命令行和 PyCharm 调试时观察进度。"""

    message = f"正在执行步骤{step_no}【{title}】"
    if detail:
        message += f"：{detail}"
    print(message)


def safe_output_stem_from_text(value: str) -> str:
    return "_".join(value.split())


def safe_output_stem(path: Path) -> str:
    return safe_output_stem_from_text(path.stem)


def markdown_filename_for_source(path: Path, output_stem: str | None = None) -> str:
    stem = safe_output_stem_from_text(output_stem) if output_stem else safe_output_stem(path)
    return f"{stem}.md"


def kb_markdown_filename_for_source(path: Path, output_stem: str | None = None) -> str:
    stem = safe_output_stem_from_text(output_stem) if output_stem else safe_output_stem(path)
    return f"{stem}.kb.md"


def ragflow_markdown_filename_for_source(path: Path, output_stem: str | None = None) -> str:
    stem = safe_output_stem_from_text(output_stem) if output_stem else safe_output_stem(path)
    return f"{stem}.ragflow.md"


def make_output_dir(output_root: Path, input_file: Path) -> Path:
    return output_root / safe_output_stem(input_file)


def convert_document(
    input_file: Path,
    output_dir: Path,
    title: str | None = None,
    output_stem: str | None = None,
    render_page_images: bool = True,
    create_zip: bool = True,
    keep_temp: bool = False,
    keep_intermediate: bool = False,
    llm_rewrite: bool = False,
    no_llm: bool = False,
    profile: str = "job-guide",
    dpi: int = 160,
) -> ConvertResult:
    """把单个 .docx 文档转换成结构化 Markdown、图片资源和可选 zip 包。"""

    input_file = input_file.resolve()
    output_dir = output_dir.resolve()
    profile_processor = get_profile_processor(profile)
    llm_active = llm_rewrite and not no_llm and profile == "job-guide"

    print(f"待转换文件：{input_file}")
    print(f"输出目录：{output_dir}")

    if not input_file.exists():
        raise FileNotFoundError(f"输入文件不存在：{input_file}")
    if input_file.suffix.lower() not in SUPPORTED_INPUTS:
        raise ValueError("仅支持 .docx 文件；请先用 Word/WPS/LibreOffice 将 .docs 另存为 .docx")

    print_step(1, "准备输出目录", str(output_dir))
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    assets_dir = output_dir / "assets"
    intermediate_dir = output_dir / "intermediate"
    assets_dir.mkdir(parents=True, exist_ok=True)
    intermediate_dir.mkdir(parents=True, exist_ok=True)

    temp_obj = tempfile.TemporaryDirectory(prefix="docflow_docx_")
    temp_dir = Path(temp_obj.name)
    zip_path = None

    try:
        print_step(2, "标准化输入文件", input_file.name)
        normalized = normalize_input(
            input_file,
            intermediate_dir,
            create_pdf=render_page_images,
        )
        doc_title = title or input_file.stem

        raw_md_path = intermediate_dir / "raw.md"
        raw_docx_json_path = intermediate_dir / "raw_docx.json"
        assets_json_path = intermediate_dir / "assets.json"
        pages_json_path = intermediate_dir / "pages.json"
        cleaned_md_path = intermediate_dir / "cleaned.md"
        structure_json_path = intermediate_dir / "structure.json"
        rewritten_md_path = intermediate_dir / "rewritten.md"
        quality_review_json_path = intermediate_dir / "quality_review.json"
        fixed_rewritten_md_path = intermediate_dir / "fixed_rewritten.md"

        assets: list[dict[str, object]] = []
        raw_docx: dict[str, object] = {"paragraphs": [], "tables": []}

        print_step(
            3,
            "提取 Markdown 文本和图片",
            normalized.docx_path.name if normalized.docx_path else input_file.name,
        )
        if normalized.docx_path:
            pandoc_media_dir = temp_dir / "pandoc_media"
            # 优先使用 Pandoc 保留更多 Markdown 结构；失败后再走 Mammoth 降级提取。
            if extract_with_pandoc(normalized.docx_path, raw_md_path, pandoc_media_dir):
                assets = normalize_asset_names(pandoc_media_dir, assets_dir)
                raw_md_path.write_text(
                    rewrite_markdown_image_paths(raw_md_path.read_text(encoding="utf-8"), assets),
                    encoding="utf-8",
                )
            else:
                raw_md_path.write_text(
                    extract_with_mammoth_fallback(normalized.docx_path, assets_dir),
                    encoding="utf-8",
                )
                assets = collect_existing_assets(assets_dir)
                if not assets:
                    # Mammoth 未落出图片时，从 docx 压缩包里直接补充提取嵌入图片。
                    assets = extract_docx_images(normalized.docx_path, assets_dir)
            raw_docx = extract_docx_structure(normalized.docx_path)

        raw_docx_json_path.write_text(
            json.dumps(raw_docx, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        assets_json_path.write_text(
            json.dumps(assets, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        print_step(4, "渲染页面预览图", "启用" if render_page_images else "跳过")
        pages: list[dict[str, object]] = []
        page_render_warning: str | None = None
        if render_page_images and normalized.pdf_path:
            try:
                pages = render_pdf_pages(normalized.pdf_path, assets_dir, dpi=dpi)
            except RuntimeError as exc:
                # MuPDF 对少数 PDF 结构树异常比较敏感；该类错误不影响 Markdown 正文生成。
                if is_mupdf_structure_tree_error(exc):
                    page_render_warning = str(exc)
                else:
                    raise
        pages_payload: object = pages
        if page_render_warning:
            pages_payload = {"pages": pages, "warning": page_render_warning}
        pages_json_path.write_text(
            json.dumps(pages_payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        print_step(5, "清洗原始 Markdown", profile)
        cleaned = clean_markdown(raw_md_path.read_text(encoding="utf-8"), profile=profile)
        cleaned_md_path.write_text(cleaned, encoding="utf-8")

        print_step(6, "解析文档结构", doc_title)
        structure = profile_processor.build_structure(cleaned, title=doc_title)
        structure_json_path.write_text(
            json.dumps(structure, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        print_step(
            7, "生成 Markdown 正文", "LLM 重组" if llm_active else "规则重组"
        )
        llm_result = None
        if llm_active:
            llm_result = rewrite_with_llm_pipeline(
                cleaned_markdown=cleaned,
                assets=assets,
                pages=pages,
                title=doc_title,
                profile=profile,
                enabled=True,
            )
        if llm_result:
            rewritten_md_path.write_text(llm_result.markdown_output, encoding="utf-8")
            quality_review_json_path.write_text(
                json.dumps(llm_result.quality_review, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            if llm_result.fixed_markdown_output:
                fixed_rewritten_md_path.write_text(
                    llm_result.fixed_markdown_output, encoding="utf-8"
                )
            body_markdown = llm_result.final_markdown
        else:
            # 没启用 LLM 或 LLM 没有返回内容时，使用本地结构化结果保证可离线产出。
            body_markdown = (
                structure_to_markdown(structure)
                if profile == "job-guide"
                else profile_processor.render_markdown(structure)
            )
            if llm_active:
                rewritten_md_path.write_text(body_markdown, encoding="utf-8")

        markdown = build_readme(
            body_markdown=body_markdown,
            source_name=input_file.name,
            assets=assets,
            pages=pages,
            title=doc_title,
        )
        markdown, markdown_structure_review = add_parent_section_overviews(markdown)
        (intermediate_dir / "markdown_structure_review.json").write_text(
            json.dumps(markdown_structure_review, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        markdown_name = markdown_filename_for_source(input_file, output_stem=output_stem)
        kb_markdown_name = kb_markdown_filename_for_source(input_file, output_stem=output_stem)
        ragflow_markdown_name = ragflow_markdown_filename_for_source(
            input_file, output_stem=output_stem
        )
        markdown_path = output_dir / markdown_name
        markdown_path.write_text(markdown, encoding="utf-8")

        print_step("7.5", "原始图文上下文建模", markdown_path.name)
        layout_context_outputs = build_layout_context_outputs(
            readme_markdown=markdown,
            assets_manifest=assets,
            raw_docx=raw_docx,
        )

        print_step(8, "知识库入库增强", markdown_path.name)
        document_meta = {
            "doc_id": input_file.stem,
            "title": doc_title,
            "source_file": input_file.name,
            "output_dir": output_dir.name,
        }
        run_kb_enhancement_pipeline(
            output_dir=output_dir,
            intermediate_dir=intermediate_dir,
            readme_markdown=markdown,
            document_meta=document_meta,
            llm_enabled=llm_active,
            source_image_context_map=layout_context_outputs["source_image_context_map"],
            layout_context_report=layout_context_outputs["layout_context_report"],
            kb_markdown_name=kb_markdown_name,
        )
        kb_markdown_path = output_dir / kb_markdown_name
        images_json_path = output_dir / "images.json"
        chunks_json_path = output_dir / "chunks.json"
        ragflow_markdown_path = output_dir / ragflow_markdown_name
        ragflow_report_path = intermediate_dir / "ragflow_markdown_report.json"
        ragflow_cleanup_report_path = intermediate_dir / "ragflow_cleanup_report.json"
        output_backup_stem = (
            safe_output_stem_from_text(output_stem) if output_stem else safe_output_stem(input_file)
        )
        kb_before_cleanup_path = (
            intermediate_dir / f"{output_backup_stem}.kb.before_cleanup.md"
        )

        print_step("8.4", "清理 RAGFlow 入库残留内容", kb_markdown_path.name)
        if kb_markdown_path.exists():
            kb_before_cleanup_path.write_text(
                kb_markdown_path.read_text(encoding="utf-8"), encoding="utf-8"
            )
        cleanup_empty_sections_from_file(
            input_path=kb_markdown_path,
            output_path=kb_markdown_path,
            report_path=ragflow_cleanup_report_path,
        )

        print_step("8.5", "生成 RAGFlow 召回增强版 Markdown", kb_markdown_path.name)
        build_ragflow_markdown_from_file(
            input_path=kb_markdown_path,
            output_path=ragflow_markdown_path,
            document_meta=document_meta,
            report_path=ragflow_report_path,
        )

        print_step(9, "校验并打包", markdown_path.name)
        validate_markdown(
            output_dir,
            markdown_name=markdown_name,
            require_pages=render_page_images
            and bool(normalized.pdf_path)
            and not page_render_warning,
            require_sections=profile == "job-guide",
        )
        validate_markdown(
            output_dir,
            markdown_name=kb_markdown_name,
            require_pages=False,
            require_sections=profile == "job-guide",
        )
        if ragflow_markdown_path.exists():
            validate_markdown(
                output_dir,
                markdown_name=ragflow_markdown_name,
                require_pages=False,
                require_sections=profile == "job-guide",
            )
        validate_json_file(images_json_path)
        validate_json_file(chunks_json_path)
        validate_json_file(ragflow_cleanup_report_path)
        validate_json_file(ragflow_report_path)

        if create_zip:
            zip_path = zip_dir(output_dir, output_dir.with_suffix(".zip"))

        if not keep_intermediate:
            preserve_intermediate_reports(
                intermediate_dir,
                [ragflow_cleanup_report_path, ragflow_report_path],
            )

        return ConvertResult(
            markdown_path=markdown_path,
            assets_dir=assets_dir,
            kb_markdown_path=kb_markdown_path,
            images_json_path=images_json_path,
            chunks_json_path=chunks_json_path,
            zip_path=zip_path,
            ragflow_markdown_path=ragflow_markdown_path if ragflow_markdown_path.exists() else None,
            ragflow_report_path=ragflow_report_path if ragflow_report_path.exists() else None,
            ragflow_cleanup_report_path=ragflow_cleanup_report_path
            if ragflow_cleanup_report_path.exists()
            else None,
        )
    finally:
        if keep_temp:
            print(f"临时目录保留在：{temp_dir}")
        else:
            temp_obj.cleanup()


def collect_existing_assets(assets_dir: Path) -> list[dict[str, object]]:
    """收集已经写入 assets 目录的 figure-* 图片，生成统一资源清单。"""

    assets = []
    for idx, path in enumerate(sorted(assets_dir.glob("figure-*")), start=1):
        assets.append(
            {
                "id": path.stem,
                "path": f"assets/{path.name}",
                "source": path.name,
                "extension": path.suffix.lower(),
                "size": path.stat().st_size,
            }
        )
    return assets


def preserve_intermediate_reports(intermediate_dir: Path, report_paths: list[Path]) -> None:
    """清理临时中间文件，同时保留 RAGFlow 相关报告作为交付产物。"""

    report_texts = {
        path: path.read_text(encoding="utf-8") for path in report_paths if path.exists()
    }
    if intermediate_dir.exists():
        shutil.rmtree(intermediate_dir)
    for path, text in report_texts.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def is_mupdf_structure_tree_error(exc: RuntimeError) -> bool:
    """判断页面渲染失败是否属于可降级处理的 MuPDF 结构树异常。"""

    message = str(exc)
    return "MuPDF error" in message and "No common ancestor in structure tree" in message
