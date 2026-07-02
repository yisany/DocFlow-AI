import pytest
from docflow_worker.parsers import (
    DeterministicParserRouter,
    RoutingError,
    default_extractor_registry,
    default_parser_registry,
)
from document_parser import (
    DocumentClassificationService,
    LlmClassifierConfig,
    LlmDocumentClassifier,
    ParserSelectionSource,
    PreflightResult,
    RoutingRequest,
    RuleDocumentClassifier,
)


class FakeLlmClient:
    def classify(self, prompt: str, timeout_seconds: float) -> str:
        return '{"parser_id":"job-guide","confidence":0.91}'


def job_guide_preflight() -> PreflightResult:
    return PreflightResult(
        format="docx",
        content_features={"title": "设备安装作业指导书", "heading_samples": ["作业流程"]},
        sampled_text="准备工作\n安全提示",
    )


def test_classifier_recommends_business_parser() -> None:
    selection = RuleDocumentClassifier().classify(job_guide_preflight())
    assert selection.parser_id == "job-guide"
    assert selection.source is ParserSelectionSource.RULE


def test_llm_classifier_uses_parser_id_contract() -> None:
    service = DocumentClassificationService(
        RuleDocumentClassifier(),
        LlmDocumentClassifier(FakeLlmClient(), LlmClassifierConfig(enabled=True)),
    )
    result = service.classify(PreflightResult(format="docx"))
    assert result.parser_id == "job-guide"
    assert result.source is ParserSelectionSource.LLM


def test_router_uses_automatic_and_user_parser_selection() -> None:
    extractors = default_extractor_registry()
    router = DeterministicParserRouter(extractors, default_parser_registry())
    automatic = RuleDocumentClassifier().classify(job_guide_preflight())
    result = router.route(
        RoutingRequest(
            doc_type="docx",
            extractor_id="docx",
            automatic_selection=automatic,
        )
    )
    assert result.routing_decision.parser_id == "job-guide"
    overridden = router.route(
        RoutingRequest(
            doc_type="docx",
            extractor_id="docx",
            automatic_selection=automatic,
            parser_id="generic",
        )
    )
    assert overridden.routing_decision.source is ParserSelectionSource.USER


def test_router_rejects_job_guide_for_text() -> None:
    fallback = RuleDocumentClassifier().classify(PreflightResult(format="txt"))
    router = DeterministicParserRouter(
        default_extractor_registry(), default_parser_registry()
    )
    with pytest.raises(RoutingError) as exc_info:
        router.route(
            RoutingRequest(
                doc_type="txt",
                extractor_id="text",
                automatic_selection=fallback,
                parser_id="job-guide",
            )
        )
    assert exc_info.value.pipeline_error.code == "parser_not_compatible"
