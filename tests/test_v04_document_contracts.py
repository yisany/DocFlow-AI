import pytest
from docflow_shared import UserAction
from document_parser import (
    ExtractionCapability,
    ExtractorCapability,
    ParserCapability,
    ParserSelection,
    ParserSelectionSource,
    PipelineError,
    PipelineStage,
    RoutingRequest,
    validate_parser_id,
)


def test_machine_identifiers_accept_canonical_values() -> None:
    assert validate_parser_id("job-guide") == "job-guide"
    with pytest.raises(ValueError):
        validate_parser_id("job_guide")


def test_extractor_and_parser_capability_matrix() -> None:
    extractor = ExtractorCapability(
        extractor_id="docx",
        supported_doc_types=frozenset({"docx"}),
        extraction_capabilities=frozenset({ExtractionCapability.PARAGRAPHS}),
        supported_options=frozenset(),
        extractor_version="1",
    )
    parser = ParserCapability(
        parser_id="generic",
        supported_doc_types=frozenset({"txt", "md", "docx"}),
        required_extraction_capabilities=frozenset({ExtractionCapability.PARAGRAPHS}),
        optional_extraction_capabilities=frozenset(),
        output_semantics=frozenset(),
        is_fallback=True,
        parser_version="1",
    )
    assert parser.is_compatible_with(extractor, "docx")
    assert not parser.is_compatible_with(extractor, "txt")


def test_parser_selection_and_routing_request_validate_values() -> None:
    selection = ParserSelection(
        parser_id="generic",
        confidence=1.0,
        source=ParserSelectionSource.FALLBACK,
        classifier_version="test",
    )
    request = RoutingRequest(
        doc_type="txt", extractor_id="text", automatic_selection=selection
    )
    assert request.parser_id is None
    with pytest.raises(ValueError, match="confidence"):
        ParserSelection(
            parser_id="generic",
            confidence=1.1,
            source=ParserSelectionSource.RULE,
            classifier_version="test",
        )


def test_pipeline_error_uses_controlled_values() -> None:
    error = PipelineError(
        stage=PipelineStage.ROUTING_FAILED,
        code="parser_not_compatible",
        message="invalid route",
        retryable=False,
        user_action=UserAction.CHANGE_PROFILE,
    )
    assert error.stage is PipelineStage.ROUTING_FAILED
