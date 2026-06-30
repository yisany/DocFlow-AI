from dataclasses import asdict, dataclass
from enum import StrEnum

from document_parser.extracted import BlockType, ExtractedDocument


class QualityLevel(StrEnum):
    OK = "ok"
    WARNING = "warning"
    DEGRADED = "degraded"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class QualityMetrics:
    extracted_block_count: int
    block_count: int
    text_character_count: int
    heading_count: int
    table_count: int
    media_count: int
    missing_location_count: int
    suspicious_text_count: int
    dangling_resource_count: int


@dataclass(frozen=True, slots=True)
class ParseQualityReport:
    quality_level: QualityLevel
    metrics: QualityMetrics
    warnings: tuple[str, ...]
    failed_checks: tuple[str, ...]
    checker_version: str

    def to_dict(self) -> dict[str, object]:
        return {
            "quality_level": self.quality_level.value,
            "metrics": asdict(self.metrics),
            "warnings": list(self.warnings),
            "failed_checks": list(self.failed_checks),
            "checker_version": self.checker_version,
        }


@dataclass(frozen=True, slots=True)
class QualityCheckerConfig:
    checker_version: str = "1"
    suspicious_sequences: tuple[str, ...] = ("\ufffd", "\x00", "Ã", "Â", "锟斤拷")

    def __post_init__(self) -> None:
        if not self.checker_version:
            raise ValueError("checker_version must not be empty")


class ParseQualityChecker:
    def __init__(self, config: QualityCheckerConfig | None = None) -> None:
        self.config = config or QualityCheckerConfig()

    def check(
        self,
        document: ExtractedDocument,
        *,
        profile: str,
        source_document: ExtractedDocument | None = None,
    ) -> ParseQualityReport:
        source_document = source_document or document
        text_blocks = tuple(block for block in document.blocks if block.text.strip())
        text = "\n".join(block.text for block in text_blocks)
        missing_locations = sum(block.source_location is None for block in document.blocks)
        suspicious_count = sum(
            text.count(sequence) for sequence in self.config.suspicious_sequences
        )
        resource_ids = {item.resource_id for item in (*document.tables, *document.media)}
        dangling_resources = sum(
            block.resource_ref is not None and block.resource_ref not in resource_ids
            for block in document.blocks
        )
        metrics = QualityMetrics(
            extracted_block_count=len(source_document.blocks),
            block_count=len(document.blocks),
            text_character_count=len(text),
            heading_count=sum(block.type is BlockType.HEADING for block in document.blocks),
            table_count=len(document.tables),
            media_count=len(document.media),
            missing_location_count=missing_locations,
            suspicious_text_count=suspicious_count,
            dangling_resource_count=dangling_resources,
        )
        warnings = list(document.warnings)
        failed_checks: list[str] = []
        level = QualityLevel.OK

        if not text_blocks and not document.tables and not document.media:
            failed_checks.append("empty_output")
            level = QualityLevel.FAILED
        elif dangling_resources:
            failed_checks.append("dangling_resource_reference")
            level = QualityLevel.FAILED
        elif suspicious_count:
            warnings.append("suspicious_text_detected")
            level = QualityLevel.DEGRADED
        elif document.blocks and missing_locations == len(document.blocks):
            warnings.append("all_source_locations_missing")
            level = QualityLevel.DEGRADED
        elif missing_locations:
            warnings.append("source_locations_missing")
            level = QualityLevel.WARNING

        if profile == "job-guide" and metrics.heading_count == 0:
            warnings.append("job_guide_headings_missing")
            if level is QualityLevel.OK:
                level = QualityLevel.WARNING
        actionable_warnings = tuple(
            warning
            for warning in document.warnings
            if not warning.startswith("optional extraction capabilities unavailable:")
        )
        if actionable_warnings and level is QualityLevel.OK:
            level = QualityLevel.WARNING

        return ParseQualityReport(
            quality_level=level,
            metrics=metrics,
            warnings=tuple(dict.fromkeys(warnings)),
            failed_checks=tuple(failed_checks),
            checker_version=self.config.checker_version,
        )
