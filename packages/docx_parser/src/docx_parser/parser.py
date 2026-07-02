from pathlib import Path

from document_parser import (
    ExtractedDocument,
    ExtractorCapability,
    ParseOptions,
    ParseResult,
    PreflightResult,
)

from docx_parser.extractor import DOCX_EXTRACTION_CAPABILITIES, extract_docx
from docx_parser.pipeline.convert import convert_document
from docx_parser.pipeline.processors.profiles import get_parser_processor
from docx_parser.preflight import DocxProbeLimits, probe_docx


class DocxParser:
    """Run the DOCX pipeline through the format-neutral parser protocol."""

    extractor_id = "docx"
    format = "docx"
    supported_extensions = frozenset({".docx"})
    capability = ExtractorCapability(
        extractor_id="docx",
        supported_doc_types=frozenset({"docx"}),
        extraction_capabilities=DOCX_EXTRACTION_CAPABILITIES,
        supported_options=frozenset(
            {
                "create_zip",
                "dpi",
                "keep_intermediate",
                "keep_temp",
                "parser_id",
                "render_pages",
                "title",
                "use_llm",
            }
        ),
        extractor_version="2",
    )

    def supports(self, source_path: Path) -> bool:
        return source_path.suffix.lower() in self.supported_extensions

    def probe(
        self, source_path: Path, limits: DocxProbeLimits | None = None
    ) -> PreflightResult:
        return probe_docx(source_path, limits)

    def extract(self, source_path: Path) -> ExtractedDocument:
        return extract_docx(source_path)

    def parse(
        self,
        source_path: Path,
        output_dir: Path,
        options: ParseOptions,
    ) -> ParseResult:
        source_path = source_path.resolve()
        output_dir = output_dir.resolve()
        if not source_path.exists():
            raise FileNotFoundError(f"DOCX source does not exist: {source_path}")
        if not self.supports(source_path):
            raise ValueError(f"Unsupported document type: {source_path.suffix or '<none>'}")
        if options.dpi <= 0:
            raise ValueError("ParseOptions.dpi must be greater than zero")

        parser_id = options.parser_id or "job-guide"
        get_parser_processor(parser_id)
        conversion = convert_document(
            input_file=source_path,
            output_dir=output_dir,
            title=options.title,
            output_stem=options.title,
            render_page_images=options.render_pages,
            create_zip=options.create_zip,
            keep_temp=options.keep_temp,
            keep_intermediate=options.keep_intermediate,
            llm_rewrite=options.use_llm,
            no_llm=not options.use_llm,
            profile=parser_id,
            dpi=options.dpi,
        )

        artifacts = sorted(
            (path for path in output_dir.rglob("*") if path.is_file()),
            key=lambda path: path.as_posix(),
        )
        if conversion.zip_path is not None:
            artifacts.append(conversion.zip_path)

        return ParseResult(
            extractor_id=self.extractor_id,
            source_path=source_path,
            output_dir=output_dir,
            primary_markdown=conversion.markdown_path,
            artifacts=tuple(artifacts),
            metadata={
                "parser_id": parser_id,
                "render_pages": options.render_pages,
                "llm_enabled": options.use_llm and parser_id == "job-guide",
                "zip_created": conversion.zip_path is not None,
                "assets_dir": str(conversion.assets_dir),
                "knowledge_markdown": str(conversion.kb_markdown_path),
                "ragflow_markdown": (
                    str(conversion.ragflow_markdown_path)
                    if conversion.ragflow_markdown_path is not None
                    else None
                ),
                "images_manifest": str(conversion.images_json_path),
                "chunks_manifest": str(conversion.chunks_json_path),
            },
        )
