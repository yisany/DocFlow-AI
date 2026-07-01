from pathlib import Path

import pytest
from docflow_worker.parsers import (
    DeterministicParserRouter,
    ParserRegistry,
    RoutingError,
    default_parser_registry,
    default_profile_registry,
)
from document_parser import (
    ClassificationSource,
    DocumentClassificationService,
    ExtractedDocument,
    ExtractionCapability,
    LlmClassifierConfig,
    LlmDocumentClassifier,
    OverrideMode,
    ParseOptions,
    ParserCapability,
    PreflightResult,
    ProfileCapability,
    RoutingRequest,
    RoutingSource,
    RuleClassifierConfig,
    RuleDocumentClassifier,
)


class FakeLlmClient:
    def __init__(self, response: str | Exception) -> None:
        self.response = response
        self.calls = 0
        self.last_prompt = ""

    def classify(self, prompt: str, timeout_seconds: float) -> str:
        self.calls += 1
        self.last_prompt = prompt
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


class GenericBusinessProcessor:
    capability = ProfileCapability(
        profile="kb-article",
        supported_document_types=frozenset({"generic"}),
        required_extraction_capabilities=frozenset({ExtractionCapability.PARAGRAPHS}),
        optional_extraction_capabilities=frozenset(),
        output_semantics=frozenset({"basic_structure"}),
        compatible_formats=frozenset({"docx"}),
        is_fallback=False,
        processor_version="1",
    )

    def process(
        self, document: ExtractedDocument, options: ParseOptions
    ) -> ExtractedDocument:
        return document


class MinimalDocxParser:
    parser_id = "docx-minimal"
    supported_extensions = frozenset({".docx"})
    capability = ParserCapability(
        parser_id="docx-minimal",
        supported_formats=frozenset({"docx"}),
        extraction_capabilities=frozenset({ExtractionCapability.PARAGRAPHS}),
        supported_options=frozenset(),
        parser_version="1",
    )

    def supports(self, source_path: Path) -> bool:
        return source_path.suffix.lower() == ".docx"


def job_guide_preflight() -> PreflightResult:
    return PreflightResult(
        format="docx",
        content_features={
            "title": "设备安装作业指导书",
            "heading_samples": ["作业流程", "作业要领", "安全提示"],
            "table_count": 1,
        },
        sampled_text="1. 准备工作\n作业要领及标准\n安全提示",
    )


def generic_preflight() -> PreflightResult:
    return PreflightResult(
        format="docx",
        content_features={"title": "项目会议纪要", "heading_samples": [], "table_count": 0},
        sampled_text="会议时间：周一\n参会人员：项目组",
    )


def test_rule_classifier_returns_stable_explainable_job_guide_result() -> None:
    classifier = RuleDocumentClassifier(RuleClassifierConfig(confidence_threshold=0.75))

    first = classifier.classify(job_guide_preflight())
    second = classifier.classify(job_guide_preflight())

    assert first == second
    assert first.document_type == "job_guide"
    assert first.source is ClassificationSource.RULE
    assert first.confidence >= 0.75
    assert "title_job_guide" in first.evidence


def test_rule_classifier_uses_generic_fallback_for_conflicting_or_empty_samples() -> None:
    classifier = RuleDocumentClassifier()

    conflicting = classifier.classify(generic_preflight())
    empty = classifier.classify(PreflightResult(format="docx"))

    assert conflicting.document_type == "generic"
    assert conflicting.source is ClassificationSource.FALLBACK
    assert "conflicting_meeting_terms" in conflicting.evidence
    assert empty.document_type == "generic"
    assert empty.confidence == 1.0


def test_llm_classifier_is_disabled_by_default() -> None:
    client = FakeLlmClient('{"document_type":"job_guide","confidence":0.99}')
    classifier = LlmDocumentClassifier(client)

    assert classifier.classify(generic_preflight()) is None
    assert client.calls == 0


@pytest.mark.parametrize(
    "response",
    [
        "not-json",
        '{"document_type":"contract","confidence":0.99}',
        '{"document_type":"job_guide","confidence":0.2}',
        TimeoutError("timeout"),
    ],
)
def test_llm_classifier_rejects_invalid_timeout_and_low_confidence_results(
    response: str | Exception,
) -> None:
    classifier = LlmDocumentClassifier(
        FakeLlmClient(response),
        LlmClassifierConfig(enabled=True, confidence_threshold=0.8),
    )

    assert classifier.classify(generic_preflight()) is None


def test_classification_service_only_calls_llm_after_rule_fallback() -> None:
    client = FakeLlmClient('{"document_type":"job_guide","confidence":0.91}')
    llm = LlmDocumentClassifier(client, LlmClassifierConfig(enabled=True))
    service = DocumentClassificationService(RuleDocumentClassifier(), llm)

    rule_result = service.classify(job_guide_preflight())
    llm_result = service.classify(generic_preflight())

    assert rule_result.source is ClassificationSource.RULE
    assert llm_result.source is ClassificationSource.LLM
    assert client.calls == 1
    assert "prompt_version=document-classification-prompt:1" in client.last_prompt


def test_router_preserves_high_confidence_rule_route() -> None:
    classification = RuleDocumentClassifier().classify(job_guide_preflight())
    router = DeterministicParserRouter(default_parser_registry(), default_profile_registry())

    result = router.route(
        RoutingRequest(
            format="docx",
            classification_result=classification,
            default_profile="generic",
        )
    )

    assert result.routing_decision.parser_id == "docx"
    assert result.routing_decision.profile == "job-guide"
    assert result.routing_decision.source is RoutingSource.ROUTER
    assert result.classification_result is classification


def test_router_uses_configured_default_only_after_fallback_classification() -> None:
    profiles = default_profile_registry()
    profiles.register(GenericBusinessProcessor())
    router = DeterministicParserRouter(default_parser_registry(), profiles)
    classification = RuleDocumentClassifier().classify(generic_preflight())

    result = router.route(
        RoutingRequest(
            format="docx",
            classification_result=classification,
            default_profile="kb-article",
        )
    )

    assert result.routing_decision.profile == "kb-article"
    assert result.routing_decision.source is RoutingSource.DEFAULT
    assert result.classification_result.document_type == "generic"


def test_router_uses_generic_without_rewriting_classification() -> None:
    classification = RuleDocumentClassifier().classify(generic_preflight())
    router = DeterministicParserRouter(default_parser_registry(), default_profile_registry())

    result = router.route(RoutingRequest(format="docx", classification_result=classification))

    assert result.routing_decision.profile == "generic"
    assert result.routing_decision.source is RoutingSource.FALLBACK
    assert result.classification_result is classification


def test_document_type_and_profile_overrides_have_distinct_sources() -> None:
    classification = RuleDocumentClassifier().classify(job_guide_preflight())
    router = DeterministicParserRouter(default_parser_registry(), default_profile_registry())

    document_type_result = router.route(
        RoutingRequest(
            format="docx",
            classification_result=classification,
            override_mode=OverrideMode.DOCUMENT_TYPE,
            document_type="generic",
        )
    )
    profile_result = router.route(
        RoutingRequest(
            format="docx",
            classification_result=classification,
            override_mode=OverrideMode.PROFILE,
            profile="generic",
        )
    )

    assert document_type_result.classification_result.source is ClassificationSource.USER
    assert document_type_result.routing_decision.source is RoutingSource.ROUTER
    assert profile_result.classification_result is classification
    assert profile_result.routing_decision.source is RoutingSource.USER_OVERRIDE


def test_profile_override_can_replace_the_classified_document_type() -> None:
    classification = RuleDocumentClassifier().classify(generic_preflight())
    router = DeterministicParserRouter(default_parser_registry(), default_profile_registry())

    result = router.route(
        RoutingRequest(
            format="docx",
            classification_result=classification,
            override_mode=OverrideMode.PROFILE,
            profile="job-guide",
        )
    )

    assert result.routing_decision.parser_id == "docx"
    assert result.routing_decision.profile == "job-guide"
    assert result.routing_decision.source is RoutingSource.USER_OVERRIDE
    assert result.classification_result is classification


def test_parser_profile_override_rejects_capability_mismatch() -> None:
    parsers = ParserRegistry()
    parsers.register(MinimalDocxParser())
    router = DeterministicParserRouter(parsers, default_profile_registry())
    classification = RuleDocumentClassifier().classify(job_guide_preflight())

    with pytest.raises(RoutingError) as exc_info:
        router.route(
            RoutingRequest(
                format="docx",
                classification_result=classification,
                override_mode=OverrideMode.PARSER_PROFILE,
                parser_id="docx-minimal",
                profile="job-guide",
            )
        )

    assert exc_info.value.pipeline_error.code == "capability_mismatch"
    assert exc_info.value.pipeline_error.stage.value == "routing_failed"


def test_explicit_document_type_and_profile_must_be_compatible() -> None:
    classification = RuleDocumentClassifier().classify(generic_preflight())
    router = DeterministicParserRouter(default_parser_registry(), default_profile_registry())

    with pytest.raises(RoutingError) as exc_info:
        router.route(
            RoutingRequest(
                format="docx",
                classification_result=classification,
                override_mode=OverrideMode.PROFILE,
                document_type="job_guide",
                profile="generic",
            )
        )

    assert exc_info.value.pipeline_error.code == "profile_not_compatible"


def test_routing_request_rejects_parser_id_without_profile() -> None:
    classification = RuleDocumentClassifier().classify(generic_preflight())

    with pytest.raises(ValueError, match="requires parser_id and profile"):
        RoutingRequest(
            format="docx",
            classification_result=classification,
            override_mode=OverrideMode.PARSER_PROFILE,
            parser_id="docx",
        )


def test_router_reports_unsupported_format_and_versions() -> None:
    classification = RuleDocumentClassifier().classify(generic_preflight())
    router = DeterministicParserRouter(default_parser_registry(), default_profile_registry())

    with pytest.raises(RoutingError) as exc_info:
        router.route(RoutingRequest(format="pdf", classification_result=classification))
    assert exc_info.value.pipeline_error.code == "unsupported_format"

    result = router.route(RoutingRequest(format="docx", classification_result=classification))
    assert "deterministic-router:1" in result.routing_decision.validated_by
