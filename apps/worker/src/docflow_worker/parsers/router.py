from dataclasses import dataclass

from docflow_shared import UserAction
from document_parser import (
    ParserSelection,
    ParserSelectionSource,
    PipelineError,
    PipelineStage,
    RoutingDecision,
    RoutingRequest,
)

from docflow_worker.parsers.registry import ExtractorRegistry, ParserRegistry, ParserRegistryError


class RoutingError(ValueError):
    def __init__(self, code: str, message: str, user_action: UserAction) -> None:
        super().__init__(message)
        self.pipeline_error = PipelineError(
            stage=PipelineStage.ROUTING_FAILED,
            code=code,
            message=message,
            retryable=False,
            user_action=user_action,
        )


@dataclass(frozen=True, slots=True)
class RoutingResult:
    selection: ParserSelection
    routing_decision: RoutingDecision


class DeterministicParserRouter:
    def __init__(
        self,
        extractor_registry: ExtractorRegistry,
        parser_registry: ParserRegistry,
        *,
        version: str = "deterministic-router:2",
    ) -> None:
        self.extractor_registry = extractor_registry
        self.parser_registry = parser_registry
        self.version = version

    def route(self, request: RoutingRequest) -> RoutingResult:
        extractor = self.extractor_registry.get_capability(request.extractor_id)
        selection = request.automatic_selection
        if request.parser_id is not None:
            selection = ParserSelection(
                parser_id=request.parser_id,
                confidence=1.0,
                source=ParserSelectionSource.USER,
                evidence=("user_selection",),
                classifier_version="user:1",
            )
        try:
            parser = self.parser_registry.get_capability(selection.parser_id)
        except ParserRegistryError as exc:
            raise RoutingError("unknown_parser", str(exc), UserAction.CHANGE_PROFILE) from exc
        if not parser.is_compatible_with(extractor, request.doc_type):
            raise RoutingError(
                "parser_not_compatible",
                f"parser {selection.parser_id} is not compatible with {request.doc_type}",
                UserAction.CHANGE_PROFILE,
            )
        decision = RoutingDecision(
            doc_type=request.doc_type,
            extractor_id=request.extractor_id,
            parser_id=selection.parser_id,
            source=selection.source,
            confidence=selection.confidence,
            evidence=selection.evidence,
            reason=(
                "validated explicit parser"
                if request.parser_id
                else "selected compatible parser"
            ),
            validated_by=(
                f"extractor-registry:{self.extractor_registry.version}",
                f"parser-registry:{self.parser_registry.version}",
                self.version,
            ),
            router_version=self.version,
        )
        return RoutingResult(selection=selection, routing_decision=decision)
