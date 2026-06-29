from dataclasses import dataclass

from docflow_shared import UserAction
from document_parser import (
    ClassificationResult,
    ClassificationSource,
    OverrideMode,
    ParserCapability,
    PipelineError,
    PipelineStage,
    ProfileCapability,
    RoutingDecision,
    RoutingRequest,
    RoutingSource,
)

from docflow_worker.parsers.registry import (
    ParserRegistry,
    ParserRegistryError,
    ProfileRegistry,
    ProfileRegistryError,
)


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
    classification_result: ClassificationResult
    routing_decision: RoutingDecision


class DeterministicParserRouter:
    def __init__(
        self,
        parser_registry: ParserRegistry,
        profile_registry: ProfileRegistry,
        *,
        version: str = "deterministic-router:1",
    ) -> None:
        self.parser_registry = parser_registry
        self.profile_registry = profile_registry
        self.version = version

    def route(self, request: RoutingRequest) -> RoutingResult:
        classification = self._effective_classification(request)
        parser_capabilities = self.parser_registry.capabilities_for_format(request.format)
        if not parser_capabilities:
            raise RoutingError(
                "unsupported_format",
                f"no parser registered for format: {request.format}",
                UserAction.REUPLOAD_FILE,
            )

        if request.override_mode is OverrideMode.PARSER_PROFILE:
            parser = self._specific_parser(request.parser_id, request.format)
            profile = self._specific_profile(request.profile)
            self._require_compatible(
                parser,
                profile,
                request.format,
                classification.document_type,
                require_document_type_match=request.document_type is not None,
            )
            return self._result(
                classification,
                parser,
                profile,
                RoutingSource.USER_OVERRIDE,
                request.override_mode,
                "validated explicit parser/profile override",
            )

        if request.override_mode is OverrideMode.PROFILE:
            profile = self._specific_profile(request.profile)
            parser = self._first_compatible_parser(
                parser_capabilities,
                profile,
                request.format,
                classification.document_type,
                require_document_type_match=request.document_type is not None,
            )
            if parser is None:
                raise RoutingError(
                    "profile_not_compatible",
                    f"profile {profile.profile} is not compatible with format {request.format}",
                    UserAction.CHANGE_PROFILE,
                )
            return self._result(
                classification,
                parser,
                profile,
                RoutingSource.USER_OVERRIDE,
                request.override_mode,
                "validated explicit profile override",
            )

        if (
            classification.source is not ClassificationSource.FALLBACK
            or request.override_mode is OverrideMode.DOCUMENT_TYPE
        ):
            exact = self._first_profile_for_document_type(
                parser_capabilities,
                request.format,
                classification.document_type,
                include_fallback=request.override_mode is OverrideMode.DOCUMENT_TYPE,
            )
            if exact is not None:
                parser, profile = exact
                return self._result(
                    classification,
                    parser,
                    profile,
                    RoutingSource.ROUTER,
                    request.override_mode,
                    "matched classified document type",
                )

        if (
            classification.source is ClassificationSource.FALLBACK
            and request.default_profile is not None
        ):
            default = self._profile_pair(
                parser_capabilities,
                request.format,
                request.default_profile,
                classification.document_type,
            )
            if default is not None:
                parser, profile = default
                return self._result(
                    classification,
                    parser,
                    profile,
                    RoutingSource.DEFAULT,
                    request.override_mode,
                    "used configured default profile after inconclusive classification",
                )

        generic = self._profile_pair(
            parser_capabilities, request.format, "generic", classification.document_type
        )
        if generic is not None:
            parser, profile = generic
            return self._result(
                classification,
                parser,
                profile,
                RoutingSource.FALLBACK,
                request.override_mode,
                "used compatible generic fallback",
            )
        raise RoutingError(
            "no_compatible_route",
            "no compatible parser/profile combination is registered",
            UserAction.CHANGE_PROFILE,
        )

    def _effective_classification(self, request: RoutingRequest) -> ClassificationResult:
        if request.document_type is None:
            return request.classification_result
        return ClassificationResult(
            document_type=request.document_type,
            confidence=1.0,
            source=ClassificationSource.USER,
            evidence=("user_selection",),
            classifier_version="user:1",
        )

    def _specific_parser(self, parser_id: str | None, format: str) -> ParserCapability:
        if parser_id is None:
            raise RoutingError(
                "parser_id_required",
                "parser_id must be provided with parser_profile override",
                UserAction.CHANGE_PROFILE,
            )
        try:
            parser = self.parser_registry.get_capability(parser_id)
        except ParserRegistryError as exc:
            raise RoutingError(
                "unknown_parser", str(exc), UserAction.CHANGE_PROFILE
            ) from exc
        if format not in parser.supported_formats:
            raise RoutingError(
                "parser_format_mismatch",
                f"parser {parser_id} does not support format {format}",
                UserAction.CHANGE_PROFILE,
            )
        return parser

    def _specific_profile(self, profile: str | None) -> ProfileCapability:
        if profile is None:
            raise RoutingError(
                "profile_required", "profile must be provided", UserAction.CHANGE_PROFILE
            )
        try:
            return self.profile_registry.get_capability(profile)
        except ProfileRegistryError as exc:
            raise RoutingError(
                "unknown_profile", str(exc), UserAction.CHANGE_PROFILE
            ) from exc

    def _first_profile_for_document_type(
        self,
        parsers: tuple[ParserCapability, ...],
        format: str,
        document_type: str,
        *,
        include_fallback: bool = False,
    ) -> tuple[ParserCapability, ProfileCapability] | None:
        for parser in sorted(parsers, key=lambda item: item.parser_id):
            profiles = self.profile_registry.compatible_profiles(parser, format, document_type)
            for profile in sorted(profiles, key=lambda item: item.profile):
                if document_type in profile.supported_document_types and (
                    include_fallback or not profile.is_fallback
                ):
                    return parser, profile
        return None

    def _profile_pair(
        self,
        parsers: tuple[ParserCapability, ...],
        format: str,
        profile_name: str,
        document_type: str,
    ) -> tuple[ParserCapability, ProfileCapability] | None:
        try:
            profile = self.profile_registry.get_capability(profile_name)
        except ProfileRegistryError:
            return None
        parser = self._first_compatible_parser(parsers, profile, format, document_type)
        return (parser, profile) if parser is not None else None

    @staticmethod
    def _first_compatible_parser(
        parsers: tuple[ParserCapability, ...],
        profile: ProfileCapability,
        format: str,
        document_type: str,
        *,
        require_document_type_match: bool = False,
    ) -> ParserCapability | None:
        if document_type not in profile.supported_document_types and (
            require_document_type_match or not profile.is_fallback
        ):
            return None
        return next(
            (
                parser
                for parser in sorted(parsers, key=lambda item: item.parser_id)
                if profile.is_compatible_with(parser, format)
            ),
            None,
        )

    @staticmethod
    def _require_compatible(
        parser: ParserCapability,
        profile: ProfileCapability,
        format: str,
        document_type: str,
        *,
        require_document_type_match: bool = False,
    ) -> None:
        if not profile.is_compatible_with(parser, format):
            raise RoutingError(
                "capability_mismatch",
                "parser capabilities do not satisfy the selected profile",
                UserAction.CHANGE_PROFILE,
            )
        if document_type not in profile.supported_document_types and (
            require_document_type_match or not profile.is_fallback
        ):
            raise RoutingError(
                "document_type_profile_mismatch",
                "selected profile does not support the document type",
                UserAction.CHANGE_PROFILE,
            )

    def _result(
        self,
        classification: ClassificationResult,
        parser: ParserCapability,
        profile: ProfileCapability,
        source: RoutingSource,
        override_mode: OverrideMode,
        reason: str,
    ) -> RoutingResult:
        return RoutingResult(
            classification_result=classification,
            routing_decision=RoutingDecision(
                parser_id=parser.parser_id,
                profile=profile.profile,
                source=source,
                reason=reason,
                override_mode=override_mode,
                validated_by=(
                    f"parser-registry:{self.parser_registry.version}",
                    f"profile-registry:{self.profile_registry.version}",
                    self.version,
                ),
                router_version=self.version,
            ),
        )
