import json
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from docflow_api.config import Settings, get_settings
from docflow_api.db import DocumentVersion, ParseArtifact, ParseJob, get_session_factory
from docflow_shared import ArtifactKind, DocumentStatus, JobStatus, UserAction
from docflow_storage import LocalFileStorage
from document_parser import (
    DocumentClassificationService,
    LlmDocumentClassifier,
    ParseOptions,
    ParseQualityChecker,
    ParseResult,
    PipelineError,
    PipelineStage,
    QualityLevel,
    RoutingRequest,
    RuleDocumentClassifier,
)
from docx_parser.pipeline.processors.llm_rewriter import load_llm_enabled
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload, sessionmaker

from docflow_worker.celery_app import celery_app
from docflow_worker.parsers import (
    DeterministicParserRouter,
    ExtractorRegistry,
    ParserRegistry,
    default_extractor_registry,
    default_parser_registry,
)

SessionFactory = sessionmaker[Session] | Callable[[], Session]


@celery_app.task(name="docflow.parse_document")
def parse_document_task(parse_job_id: str) -> str:
    process_parse_job(parse_job_id)
    return parse_job_id


def process_parse_job(
    parse_job_id: str,
    *,
    session_factory: SessionFactory | None = None,
    settings: Settings | None = None,
    registry: ExtractorRegistry | None = None,
    parser_registry: ParserRegistry | None = None,
    classification_service: DocumentClassificationService | None = None,
    options: ParseOptions | None = None,
    quality_checker: ParseQualityChecker | None = None,
) -> ParseJob:
    settings = settings or get_settings()
    registry = registry or default_extractor_registry()
    parser_registry = parser_registry or default_parser_registry()
    classification_service = classification_service or DocumentClassificationService(
        RuleDocumentClassifier(), LlmDocumentClassifier(None)
    )
    quality_checker = quality_checker or ParseQualityChecker()
    storage = LocalFileStorage(settings.storage_root)
    session_factory = session_factory or get_session_factory(settings)

    with session_factory() as session:
        job = load_parse_job(session, parse_job_id)
        if job.status == JobStatus.DONE:
            return job
        if job.status not in {JobStatus.UPLOADED, JobStatus.PARSING}:
            raise ParseJobWorkerError(f"parse job is not executable: {job.status}")

        job.status = JobStatus.PARSING
        job.progress_percent = 10
        job.error_message = None
        job.pipeline_error = None
        job.document_version.document.status = DocumentStatus.PARSING
        session.commit()

        stage = PipelineStage.FORMAT_VALIDATION_FAILED
        try:
            source_path = storage.resolve_path(job.document_version.storage_key)
            output_key = f"parse_jobs/{job.id}/outputs"
            output_dir = storage.resolve_path(output_key)
            output_dir.mkdir(parents=True, exist_ok=True)
            initial_extractor = registry.get_for_path(source_path)
            stage = PipelineStage.PREFLIGHT_FAILED
            if (
                job.routing_snapshot is None
                and hasattr(initial_extractor, "probe")
                and hasattr(initial_extractor, "capability")
            ):
                job.routing_snapshot = create_routing_snapshot(
                    job,
                    source_path,
                    registry,
                    parser_registry,
                    classification_service,
                )
                session.commit()
            parser_id = (
                job.routing_snapshot["parser"]["parser_id"] if job.routing_snapshot else None
            )
            extractor = initial_extractor
            parse_options = options or ParseOptions(
                title=job.document_version.document.title,
                use_llm=load_llm_enabled(),
                parser_id=parser_id,
            )
            quality_artifact: Path | None = None
            if hasattr(extractor, "extract") and parser_id is not None:
                stage = PipelineStage.PARSER_FAILED
                extracted = extractor.extract(source_path)
                stage = PipelineStage.PROCESSOR_FAILED
                processed = parser_registry.get(parser_id).process(extracted, parse_options)
                stage = PipelineStage.QUALITY_CHECK_FAILED
                report = quality_checker.check(
                    processed,
                    profile=parser_id,
                    source_document=extracted,
                )
                job.quality_report = report.to_dict()
                session.commit()
                if report.quality_level is QualityLevel.FAILED:
                    job.status = JobStatus.FAIL
                    job.progress_percent = 100
                    job.pipeline_error = pipeline_error_dict(
                        PipelineError(
                            stage=PipelineStage.PROCESSOR_FAILED,
                            code="parse_quality_failed",
                            message="Parsed document did not meet the minimum quality threshold",
                            retryable=False,
                            user_action=UserAction.CHANGE_PROFILE,
                        )
                    )
                    job.error_message = job.pipeline_error["message"]
                    job.document_version.document.status = DocumentStatus.PARSE_FAIL
                    session.commit()
                    session.refresh(job)
                    return job
                stage = PipelineStage.ARTIFACT_WRITE_FAILED
                quality_artifact = output_dir / "parse_quality.json"

            stage = PipelineStage.PARSER_FAILED
            result = extractor.parse(
                source_path,
                output_dir,
                parse_options,
            )
            if quality_artifact is not None:
                stage = PipelineStage.ARTIFACT_WRITE_FAILED
                quality_artifact.write_text(
                    json.dumps(job.quality_report, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
                result = replace(result, artifacts=(*result.artifacts, quality_artifact))
            stage = PipelineStage.ARTIFACT_WRITE_FAILED
            replace_artifacts(session, job, result, storage)
            job.status = JobStatus.DONE
            job.progress_percent = 100
            job.document_version.document.status = DocumentStatus.PARSED
            session.commit()
            session.refresh(job)
            return job
        except Exception as exc:
            job.status = JobStatus.FAIL
            job.progress_percent = 100
            job.error_message = sanitize_error(exc, storage.root)
            job.pipeline_error = pipeline_error_dict(
                getattr(exc, "pipeline_error", None)
                or PipelineError(
                    stage=stage,
                    code=error_code_for_stage(stage),
                    message=job.error_message,
                    retryable=stage in {PipelineStage.ARTIFACT_WRITE_FAILED},
                    user_action=user_action_for_stage(stage),
                )
            )
            job.document_version.document.status = DocumentStatus.PARSE_FAIL
            session.commit()
            session.refresh(job)
            return job


def load_parse_job(session: Session, parse_job_id: str) -> ParseJob:
    job = session.scalar(
        select(ParseJob)
        .where(ParseJob.id == parse_job_id)
        .options(
            selectinload(ParseJob.document_version).selectinload(DocumentVersion.document),
            selectinload(ParseJob.artifacts),
        )
    )
    if job is None:
        raise ParseJobWorkerError(f"parse job not found: {parse_job_id}")
    return job


def replace_artifacts(
    session: Session,
    job: ParseJob,
    result: ParseResult,
    storage: LocalFileStorage,
) -> None:
    job.artifacts.clear()
    session.flush()

    artifact_paths = [result.primary_markdown, *result.artifacts]
    seen_keys: set[str] = set()
    for artifact_path in artifact_paths:
        path = artifact_path.resolve()
        if not path.is_file():
            continue
        storage_key = path.relative_to(storage.root).as_posix()
        if storage_key in seen_keys:
            continue
        seen_keys.add(storage_key)
        job.artifacts.append(
            ParseArtifact(
                artifact_kind=artifact_kind_for_path(path),
                filename=path.name,
                storage_key=storage_key,
                file_size_bytes=path.stat().st_size,
                content_type=content_type_for_path(path),
            )
        )


def artifact_kind_for_path(path: Path) -> ArtifactKind:
    suffix = path.suffix.lower()
    if suffix in {".md", ".markdown"}:
        return ArtifactKind.MARKDOWN
    if suffix == ".json":
        return ArtifactKind.JSON
    if suffix in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
        return ArtifactKind.IMAGE
    if suffix == ".zip":
        return ArtifactKind.ZIP
    return ArtifactKind.OTHER


def content_type_for_path(path: Path) -> str | None:
    suffix = path.suffix.lower()
    return {
        ".md": "text/markdown",
        ".markdown": "text/markdown",
        ".json": "application/json",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".gif": "image/gif",
        ".webp": "image/webp",
        ".zip": "application/zip",
    }.get(suffix)


def sanitize_error(exc: Exception, storage_root: Path) -> str:
    message = str(exc).replace(str(storage_root), "<storage>")
    return f"{type(exc).__name__}: {message}"[:500]


def pipeline_error_dict(error: PipelineError) -> dict[str, object]:
    return {
        "stage": error.stage.value,
        "code": error.code,
        "message": error.message,
        "retryable": error.retryable,
        "user_action": error.user_action.value,
    }


def error_code_for_stage(stage: PipelineStage) -> str:
    return {
        PipelineStage.FORMAT_VALIDATION_FAILED: "format_validation_failed",
        PipelineStage.PREFLIGHT_FAILED: "preflight_failed",
        PipelineStage.CLASSIFICATION_FAILED: "classification_failed",
        PipelineStage.ROUTING_FAILED: "routing_failed",
        PipelineStage.PARSER_FAILED: "parser_failed",
        PipelineStage.PROCESSOR_FAILED: "processor_failed",
        PipelineStage.ARTIFACT_WRITE_FAILED: "artifact_write_failed",
        PipelineStage.QUALITY_CHECK_FAILED: "quality_checker_exception",
    }[stage]


def user_action_for_stage(stage: PipelineStage) -> UserAction:
    return {
        PipelineStage.FORMAT_VALIDATION_FAILED: UserAction.REUPLOAD_FILE,
        PipelineStage.PREFLIGHT_FAILED: UserAction.REUPLOAD_FILE,
        PipelineStage.CLASSIFICATION_FAILED: UserAction.CHANGE_PROFILE,
        PipelineStage.ROUTING_FAILED: UserAction.CHANGE_PROFILE,
        PipelineStage.PARSER_FAILED: UserAction.REUPLOAD_FILE,
        PipelineStage.PROCESSOR_FAILED: UserAction.CHANGE_PROFILE,
        PipelineStage.ARTIFACT_WRITE_FAILED: UserAction.RETRY_LATER,
        PipelineStage.QUALITY_CHECK_FAILED: UserAction.CONTACT_ADMIN,
    }[stage]


class ParseJobWorkerError(RuntimeError):
    pass


def create_routing_snapshot(
    job: ParseJob,
    source_path: Path,
    extractor_registry: ExtractorRegistry,
    parser_registry: ParserRegistry,
    classification_service: DocumentClassificationService,
) -> dict[str, object]:
    extractor = extractor_registry.get_for_path(source_path)
    if not hasattr(extractor, "probe") or not hasattr(extractor, "capability"):
        raise ParseJobWorkerError("registered extractor does not support routing contracts")
    preflight = extractor.probe(source_path)
    selection = classification_service.classify(preflight)
    overrides = job.routing_overrides or {}
    request = RoutingRequest(
        doc_type=extractor_registry.doc_type_for_path(source_path),
        extractor_id=extractor.extractor_id,
        automatic_selection=selection,
        parser_id=overrides.get("parser_id"),
    )
    result = DeterministicParserRouter(extractor_registry, parser_registry).route(request)
    decision = result.routing_decision
    extractor_capability = extractor_registry.get_capability(decision.extractor_id)
    parser_capability = parser_registry.get_capability(decision.parser_id)
    rule_classifier = classification_service.rule_classifier
    llm_classifier = classification_service.llm_classifier
    return {
        "schema_version": "2",
        "doc_type": decision.doc_type,
        "extractor": {
            "extractor_id": decision.extractor_id,
            "version": extractor_capability.extractor_version,
        },
        "parser": {
            "parser_id": decision.parser_id,
            "source": decision.source.value,
            "confidence": decision.confidence,
            "evidence": list(decision.evidence),
            "classifier_version": result.selection.classifier_version,
            "version": parser_capability.parser_version,
        },
        "routing": {
            "reason": decision.reason,
            "validated_by": list(decision.validated_by),
            "router_version": decision.router_version,
        },
        "extractor_registry_version": extractor_registry.version,
        "parser_registry_version": parser_registry.version,
        "capability_schema_version": "2",
        "classifier_version": result.selection.classifier_version,
        "classification_rule_version": rule_classifier.config.rule_version,
        "llm_adapter_version": (
            llm_classifier.config.adapter_version
            if llm_classifier is not None and llm_classifier.config.enabled
            else None
        ),
        "llm_prompt_version": (
            llm_classifier.config.prompt_version
            if llm_classifier is not None and llm_classifier.config.enabled
            else None
        ),
        "router_version": decision.router_version,
        "config_version": "default:1",
        "created_at": datetime.now(UTC).isoformat(),
    }
