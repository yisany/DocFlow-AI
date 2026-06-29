from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from docflow_shared import UserAction

from document_parser.identifiers import (
    validate_document_type,
    validate_parser_id,
    validate_profile,
)


class ClassificationSource(StrEnum):
    USER = "user"
    RULE = "rule"
    LLM = "llm"
    FALLBACK = "fallback"


class RoutingSource(StrEnum):
    ROUTER = "router"
    USER_OVERRIDE = "user_override"
    DEFAULT = "default"
    FALLBACK = "fallback"


class OverrideMode(StrEnum):
    NONE = "none"
    DOCUMENT_TYPE = "document_type"
    PROFILE = "profile"
    PARSER_PROFILE = "parser_profile"


@dataclass(frozen=True, slots=True)
class RoutingRequest:
    format: str
    classification_result: "ClassificationResult"
    override_mode: OverrideMode = OverrideMode.NONE
    document_type: str | None = None
    profile: str | None = None
    parser_id: str | None = None
    default_profile: str | None = None

    def __post_init__(self) -> None:
        if not self.format:
            raise ValueError("format must not be empty")
        if not isinstance(self.override_mode, OverrideMode):
            raise ValueError("override_mode must be an OverrideMode")
        if self.document_type is not None:
            validate_document_type(self.document_type)
        if self.profile is not None:
            validate_profile(self.profile)
        if self.parser_id is not None:
            validate_parser_id(self.parser_id)
        if self.default_profile is not None:
            validate_profile(self.default_profile)
        if self.override_mode is OverrideMode.NONE:
            if any((self.document_type, self.profile, self.parser_id)):
                raise ValueError("override values require an override_mode")
        elif self.override_mode is OverrideMode.DOCUMENT_TYPE:
            if self.document_type is None or self.profile is not None or self.parser_id is not None:
                raise ValueError("document_type override only accepts document_type")
        elif self.override_mode is OverrideMode.PROFILE:
            if self.profile is None or self.parser_id is not None:
                raise ValueError("profile override requires profile without parser_id")
        elif self.override_mode is OverrideMode.PARSER_PROFILE:
            if self.profile is None or self.parser_id is None:
                raise ValueError("parser_profile override requires parser_id and profile")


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
        _validate_json_mapping(self.content_features, "content_features")


@dataclass(frozen=True, slots=True)
class ClassificationResult:
    document_type: str
    confidence: float
    source: ClassificationSource
    evidence: tuple[str, ...] = ()
    classifier_version: str = ""

    def __post_init__(self) -> None:
        validate_document_type(self.document_type)
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0 and 1")
        if not isinstance(self.source, ClassificationSource):
            raise ValueError("source must be a ClassificationSource")
        if not self.classifier_version:
            raise ValueError("classifier_version must not be empty")


@dataclass(frozen=True, slots=True)
class RoutingDecision:
    parser_id: str
    profile: str
    source: RoutingSource
    reason: str
    override_mode: OverrideMode = OverrideMode.NONE
    validated_by: tuple[str, ...] = ()
    validation_errors: tuple[str, ...] = ()
    router_version: str = ""

    def __post_init__(self) -> None:
        validate_parser_id(self.parser_id)
        validate_profile(self.profile)
        if not isinstance(self.source, RoutingSource):
            raise ValueError("source must be a RoutingSource")
        if not isinstance(self.override_mode, OverrideMode):
            raise ValueError("override_mode must be an OverrideMode")
        if self.override_mode in {OverrideMode.PROFILE, OverrideMode.PARSER_PROFILE}:
            if self.source is not RoutingSource.USER_OVERRIDE:
                raise ValueError("profile overrides require source=user_override")
        elif self.source is RoutingSource.USER_OVERRIDE:
            raise ValueError("source=user_override requires a profile override")
        if (
            self.override_mode is OverrideMode.DOCUMENT_TYPE
            and self.source is not RoutingSource.ROUTER
        ):
            raise ValueError("document_type override requires source=router")
        if not self.reason:
            raise ValueError("reason must not be empty")
        if not self.router_version:
            raise ValueError("router_version must not be empty")


@dataclass(frozen=True, slots=True)
class RoutingSnapshot:
    classification_result: ClassificationResult
    routing_decision: RoutingDecision
    selected_parser_version: str
    selected_processor_version: str
    parser_registry_version: str
    profile_registry_version: str
    capability_schema_version: str
    classifier_version: str
    classification_rule_version: str
    router_version: str
    config_version: str
    created_at: str
    llm_adapter_version: str | None = None
    llm_prompt_version: str | None = None

    def __post_init__(self) -> None:
        required_versions = (
            self.selected_parser_version,
            self.selected_processor_version,
            self.parser_registry_version,
            self.profile_registry_version,
            self.capability_schema_version,
            self.classifier_version,
            self.classification_rule_version,
            self.router_version,
            self.config_version,
            self.created_at,
        )
        if any(not value for value in required_versions):
            raise ValueError("routing snapshot version fields must not be empty")


@dataclass(frozen=True, slots=True)
class PipelineError:
    stage: PipelineStage
    code: str
    message: str
    retryable: bool
    user_action: UserAction

    def __post_init__(self) -> None:
        if not isinstance(self.stage, PipelineStage):
            raise ValueError("stage must be a PipelineStage")
        if not self.code or not self.message:
            raise ValueError("code and message must not be empty")
        if not isinstance(self.user_action, UserAction):
            raise ValueError("user_action must be a UserAction")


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
