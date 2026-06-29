from collections.abc import Callable
from pathlib import Path

from docflow_shared import DocumentStatus, JobStatus
from document_parser import OverrideMode
from sqlalchemy import select
from sqlalchemy.orm import Session

from docflow_api.db import DocumentVersion, ParseJob

EnqueueParseJob = Callable[[str], object]

ACTIVE_PARSE_JOB_STATUSES = frozenset({JobStatus.UPLOADED, JobStatus.PARSING})
RETRYABLE_PARSE_JOB_STATUSES = frozenset({JobStatus.FAIL})


def create_parse_job(
    session: Session,
    document_version_id: str,
    enqueue_parse_job: EnqueueParseJob,
    *,
    routing_overrides: dict | None = None,
    routing_snapshot: dict | None = None,
) -> ParseJob:
    document_version = session.get(DocumentVersion, document_version_id)
    if document_version is None:
        raise ParseJobDispatchError(f"document version not found: {document_version_id}")

    active_job = find_active_parse_job(session, document_version_id)
    if active_job is not None:
        return active_job

    job = ParseJob(
        document_version_id=document_version_id,
        status=JobStatus.UPLOADED,
        routing_overrides=routing_overrides,
        routing_snapshot=routing_snapshot,
    )
    document_version.document.status = DocumentStatus.UPLOADED
    session.add(job)
    session.commit()
    session.refresh(job)

    try:
        enqueue_parse_job(job.id)
    except Exception as exc:
        job.status = JobStatus.FAIL
        job.document_version.document.status = DocumentStatus.PARSE_FAIL
        job.error_message = sanitize_dispatch_error(exc)
        session.commit()
        session.refresh(job)
        raise ParseJobDispatchError(job.error_message) from exc

    return job


def retry_parse_job(
    session: Session,
    parse_job_id: str,
    enqueue_parse_job: EnqueueParseJob,
) -> ParseJob:
    original_job = session.get(ParseJob, parse_job_id)
    if original_job is None:
        raise ParseJobNotRetryableError(f"parse job not found: {parse_job_id}")
    if original_job.status not in RETRYABLE_PARSE_JOB_STATUSES:
        raise ParseJobNotRetryableError(f"parse job is not retryable: {original_job.status}")

    return create_parse_job(
        session,
        original_job.document_version_id,
        enqueue_parse_job,
        routing_overrides=original_job.routing_overrides,
        routing_snapshot=original_job.routing_snapshot,
    )


def routing_overrides_for_request(
    *,
    original_filename: str,
    document_type: str | None,
    profile: str | None,
    parser_id: str | None,
) -> dict | None:
    if parser_id is not None and profile is None:
        raise ParseJobRoutingError("parser_id requires profile")
    if parser_id is not None:
        mode = OverrideMode.PARSER_PROFILE
    elif profile is not None:
        mode = OverrideMode.PROFILE
    elif document_type is not None:
        mode = OverrideMode.DOCUMENT_TYPE
    else:
        return None

    format_name = format_for_filename(original_filename)
    expected_parser = {"docx": "docx", "markdown": "markdown", "txt": "text"}[format_name]
    if parser_id is not None and parser_id != expected_parser:
        raise ParseJobRoutingError(f"parser {parser_id} is not compatible with {format_name}")
    if profile is not None and profile not in {"generic", "job-guide"}:
        raise ParseJobRoutingError(f"unknown profile: {profile}")
    if profile == "job-guide" and format_name != "docx":
        raise ParseJobRoutingError("job-guide profile only supports docx")
    if document_type is not None and document_type not in {"generic", "job_guide"}:
        raise ParseJobRoutingError(f"unknown document_type: {document_type}")
    if document_type == "job_guide" and profile == "generic":
        raise ParseJobRoutingError("generic profile does not support explicit job_guide type")
    if document_type == "generic" and profile == "job-guide":
        raise ParseJobRoutingError("job-guide profile does not support generic type")

    return {
        "override_mode": mode.value,
        "document_type": document_type,
        "profile": profile,
        "parser_id": parser_id,
        "format": format_name,
    }


def format_for_filename(filename: str) -> str:
    extension = Path(filename).suffix.lower()
    try:
        return {".docx": "docx", ".md": "markdown", ".markdown": "markdown", ".txt": "txt"}[
            extension
        ]
    except KeyError as exc:
        raise ParseJobRoutingError(f"unsupported document extension: {extension}") from exc


def find_active_parse_job(session: Session, document_version_id: str) -> ParseJob | None:
    return session.scalar(
        select(ParseJob)
        .where(
            ParseJob.document_version_id == document_version_id,
            ParseJob.status.in_(ACTIVE_PARSE_JOB_STATUSES),
        )
        .order_by(ParseJob.created_at.desc())
    )


def sanitize_dispatch_error(exc: Exception) -> str:
    return f"{type(exc).__name__}: {exc}"[:500]


class ParseJobDispatchError(RuntimeError):
    pass


class ParseJobNotRetryableError(RuntimeError):
    pass


class ParseJobRoutingError(ValueError):
    pass
