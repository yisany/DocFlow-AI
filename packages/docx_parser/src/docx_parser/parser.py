from pathlib import Path

from document_parser import (
    ExtractionCapability,
    ParseOptions,
    ParserCapability,
    ParseResult,
)

from docx_parser.pipeline.convert import convert_document


class DocxParser:
    """Run the DOCX pipeline through the format-neutral parser protocol."""

    parser_id = "docx"
    supported_extensions = frozenset({".docx"})
    capability = ParserCapability(
        parser_id="docx",
        supported_formats=frozenset({"docx"}),
        extraction_capabilities=frozenset(
            {
                ExtractionCapability.HEADINGS,
                ExtractionCapability.PARAGRAPHS,
                ExtractionCapability.LISTS,
                ExtractionCapability.TABLES_STRUCTURED,
                ExtractionCapability.MEDIA_REF,
                ExtractionCapability.MEDIA_EXTRACT,
                ExtractionCapability.SOURCE_LOCATION,
                ExtractionCapability.METADATA,
            }
        ),
        supported_options=frozenset(
            {
                "create_zip",
                "dpi",
                "keep_intermediate",
                "keep_temp",
                "profile",
                "render_pages",
                "title",
                "use_llm",
            }
        ),
        parser_version="1",
    )

    def supports(self, source_path: Path) -> bool:
        return source_path.suffix.lower() in self.supported_extensions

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
            profile=options.profile or "job-guide",
            dpi=options.dpi,
        )

        artifacts = sorted(
            (path for path in output_dir.rglob("*") if path.is_file()),
            key=lambda path: path.as_posix(),
        )
        if conversion.zip_path is not None:
            artifacts.append(conversion.zip_path)

        return ParseResult(
            parser_id=self.parser_id,
            source_path=source_path,
            output_dir=output_dir,
            primary_markdown=conversion.markdown_path,
            artifacts=tuple(artifacts),
            metadata={
                "profile": options.profile or "job-guide",
                "render_pages": options.render_pages,
                "llm_enabled": options.use_llm,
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
