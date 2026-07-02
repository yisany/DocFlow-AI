from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from docflow_shared import UserAction

from document_parser.identifiers import validate_parser_id


class ParserSelectionSource(StrEnum):
    RULE = "rule"
    LLM = "llm"
    FALLBACK = "fallback"
    USER = "user"


@dataclass(frozen=True, slots=True)
class ParserSelection:
    parser_id: str
    confidence: float
    source: ParserSelectionSource
    evidence: tuple[str, ...] = ()
    classifier_version: str = ""

    def __post_init__(self) -> None:
        validate_parser_id(self.parser_id)
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1")
        if not isinstance(self.source, ParserSelectionSource):
            raise ValueError("source must be a ParserSelectionSource")
        if not self.classifier_version:
            raise ValueError("classifier_version must not be empty")


@dataclass(frozen=True, slots=True)
class RoutingRequest:
    doc_type: str
    extractor_id: str
    automatic_selection: ParserSelection
    parser_id: str | None = None

    def __post_init__(self) -> None:
        if not self.doc_type:
            raise ValueError("doc_type must not be empty")
        validate_parser_id(self.extractor_id)
        if self.parser_id is not None:
            validate_parser_id(self.parser_id)


@dataclass(frozen=True, slots=True)
class RoutingDecision:
    doc_type: str
    extractor_id: str
    parser_id: str
    source: ParserSelectionSource
    confidence: float
    evidence: tuple[str, ...]
    reason: str
    validated_by: tuple[str, ...]
    router_version: str


class PipelineStage(StrEnum):
    FORMAT_VALIDATION_FAILED = "format_validation_failed"
    PREFLIGHT_FAILED = "preflight_failed"
    CLASSIFICATION_FAILED = "classification_failed"
    ROUTING_FAILED = "routing_failed"
    PARSER_FAILED = "parser_failed"
    PROCESSOR_FAILED = "processor_failed"
    ARTIFACT_WRITE_FAILED = "artifact_write_failed"
    QUALITY_CHECK_FAILED = "quality_check_failed"


@dataclass(frozen=True, slots=True)
class PreflightResult:
    format: str
    content_features: dict[str, Any] = field(default_factory=dict)
    sampled_text: str = ""
    warnings: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.format:
            raise ValueError("format must not be empty")


@dataclass(frozen=True, slots=True)
class PipelineError:
    stage: PipelineStage
    code: str
    message: str
    retryable: bool
    user_action: UserAction


def _validate_json_mapping(value: dict[str, Any], field_name: str) -> None:
    if not isinstance(value, dict) or any(not isinstance(key, str) for key in value):
        raise ValueError(f"{field_name} must be a string-keyed dictionary")
    _validate_json_value(value, field_name)


def _validate_json_value(value: Any, field_name: str) -> None:
    if value is None or isinstance(value, str | int | float | bool):
        return
    if isinstance(value, list | tuple):
        for item in value:
            _validate_json_value(item, field_name)
        return
    if isinstance(value, dict) and all(isinstance(key, str) for key in value):
        for item in value.values():
            _validate_json_value(item, field_name)
        return
    raise ValueError(f"{field_name} contains a non-serializable value")
