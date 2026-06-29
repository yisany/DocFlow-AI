from datetime import UTC, datetime

import pytest
from docflow_shared import UserAction
from document_parser import (
    BlockType,
    ClassificationResult,
    ClassificationSource,
    ExtractedBlock,
    ExtractedDocument,
    ExtractedMedia,
    ExtractedTable,
    ExtractionCapability,
    OverrideMode,
    PipelineError,
    PipelineStage,
    PreflightResult,
    RoutingDecision,
    RoutingSnapshot,
    RoutingSource,
    SourceLocation,
    SourceLocationKind,
    SourceSpan,
    validate_document_type,
    validate_parser_id,
    validate_profile,
)


@pytest.mark.parametrize(
    ("validator", "valid_value"),
    [
        (validate_document_type, "job_guide"),
        (validate_profile, "job-guide"),
        (validate_parser_id, "pdf-ocr"),
    ],
)
def test_machine_identifier_validators_accept_canonical_values(
    validator: object, valid_value: str
) -> None:
    assert callable(validator)
    assert validator(valid_value) == valid_value


@pytest.mark.parametrize(
    ("validator", "invalid_value"),
    [
        (validate_document_type, "jobGuide"),
        (validate_document_type, "job-guide"),
        (validate_profile, "job_guide"),
        (validate_profile, "Job-guide"),
        (validate_parser_id, "-docx"),
        (validate_parser_id, "pdf_Ocr"),
        (validate_parser_id, ""),
    ],
)
def test_machine_identifier_validators_reject_noncanonical_values(
    validator: object, invalid_value: str
) -> None:
    assert callable(validator)
    with pytest.raises(ValueError, match="invalid"):
        validator(invalid_value)


def test_controlled_enums_reject_unknown_values() -> None:
    with pytest.raises(ValueError):
        ExtractionCapability("tables")
    with pytest.raises(ValueError):
        UserAction("open_ticket")


def test_routing_models_keep_classification_and_override_sources_separate() -> None:
    classification = ClassificationResult(
        document_type="job_guide",
        confidence=1.0,
        source=ClassificationSource.USER,
        evidence=("user_selection",),
        classifier_version="1",
    )
    decision = RoutingDecision(
        parser_id="docx",
        profile="job-guide",
        source=RoutingSource.USER_OVERRIDE,
        reason="compatible explicit profile",
        override_mode=OverrideMode.PROFILE,
        validated_by=("capability-schema:1",),
        router_version="1",
    )
    snapshot = RoutingSnapshot(
        classification_result=classification,
        routing_decision=decision,
        selected_parser_version="1",
        selected_processor_version="1",
        parser_registry_version="1",
        profile_registry_version="1",
        capability_schema_version="1",
        classifier_version="1",
        classification_rule_version="1",
        router_version="1",
        config_version="test",
        created_at=datetime.now(UTC).isoformat(),
    )

    assert snapshot.classification_result.source is ClassificationSource.USER
    assert snapshot.routing_decision.source is RoutingSource.USER_OVERRIDE
    assert snapshot.llm_adapter_version is None
    assert snapshot.llm_prompt_version is None


def test_routing_models_reject_invalid_values() -> None:
    with pytest.raises(ValueError, match="confidence"):
        ClassificationResult(
            document_type="generic",
            confidence=1.1,
            source=ClassificationSource.RULE,
            classifier_version="1",
        )
    with pytest.raises(ValueError, match="ClassificationSource"):
        ClassificationResult(
            document_type="generic",
            confidence=0.5,
            source="rule",  # type: ignore[arg-type]
            classifier_version="1",
        )
    with pytest.raises(ValueError, match="serializable"):
        PreflightResult(format="docx", content_features={"bad": object()})
    with pytest.raises(ValueError, match="user_override"):
        RoutingDecision(
            parser_id="docx",
            profile="generic",
            source=RoutingSource.ROUTER,
            reason="invalid source",
            override_mode=OverrideMode.PROFILE,
            router_version="1",
        )
    with pytest.raises(ValueError, match="source=router"):
        RoutingDecision(
            parser_id="docx",
            profile="generic",
            source=RoutingSource.DEFAULT,
            reason="invalid source",
            override_mode=OverrideMode.DOCUMENT_TYPE,
            router_version="1",
        )


def test_pipeline_error_uses_controlled_stage_and_user_action() -> None:
    error = PipelineError(
        stage=PipelineStage.ROUTING_FAILED,
        code="profile_not_compatible",
        message="The selected profile is not compatible with this format.",
        retryable=False,
        user_action=UserAction.CHANGE_PROFILE,
    )

    assert error.stage is PipelineStage.ROUTING_FAILED
    assert error.user_action is UserAction.CHANGE_PROFILE


def test_extracted_document_preserves_order_and_resource_references() -> None:
    document = ExtractedDocument(
        blocks=(
            ExtractedBlock(
                block_id="heading-1",
                type=BlockType.HEADING,
                order_index=0,
                text="Procedure",
                level=1,
                source_location=SourceLocation(SourceLocationKind.PARAGRAPH, index=0),
                source_span=SourceSpan(start=0, end=9),
            ),
            ExtractedBlock(
                block_id="table-block-1",
                type=BlockType.TABLE,
                order_index=1,
                resource_ref="table-1",
                source_location=SourceLocation(SourceLocationKind.TABLE, index=0),
            ),
            ExtractedBlock(
                block_id="image-block-1",
                type=BlockType.IMAGE,
                order_index=2,
                resource_ref="image-1",
                source_location=SourceLocation(SourceLocationKind.NODE, reference="image/1"),
            ),
        ),
        tables=(ExtractedTable(resource_id="table-1", rows=(("A", "B"),)),),
        media=(ExtractedMedia(resource_id="image-1", media_type="image/png"),),
    )

    assert [block.order_index for block in document.blocks] == [0, 1, 2]


@pytest.mark.parametrize(
    "blocks, message",
    [
        (
            (
                ExtractedBlock("same", BlockType.PARAGRAPH, 0),
                ExtractedBlock("same", BlockType.PARAGRAPH, 1),
            ),
            "block_id",
        ),
        (
            (
                ExtractedBlock("one", BlockType.PARAGRAPH, 1),
                ExtractedBlock("two", BlockType.PARAGRAPH, 0),
            ),
            "order_index",
        ),
        (
            (ExtractedBlock("table", BlockType.TABLE, 0, resource_ref="missing"),),
            "dangling",
        ),
    ],
)
def test_extracted_document_rejects_invalid_order_and_references(
    blocks: tuple[ExtractedBlock, ...], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        ExtractedDocument(blocks=blocks)


def test_extracted_document_rejects_resource_type_mismatch() -> None:
    with pytest.raises(ValueError, match="table resource"):
        ExtractedDocument(
            blocks=(
                ExtractedBlock("table", BlockType.TABLE, 0, resource_ref="image-1"),
            ),
            media=(ExtractedMedia(resource_id="image-1", media_type="image/png"),),
        )
