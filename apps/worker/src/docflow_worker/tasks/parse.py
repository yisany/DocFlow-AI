from collections.abc import Callable
from pathlib import Path

from docflow_api.config import Settings, get_settings
from docflow_api.db import DocumentVersion, ParseArtifact, ParseJob, get_session_factory
from docflow_shared import ArtifactKind, DocumentStatus, JobStatus
from docflow_storage import LocalFileStorage
from document_parser import ParseOptions, ParseResult
from docx_parser.pipeline.processors.llm_rewriter import load_llm_enabled
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload, sessionmaker

from docflow_worker.celery_app import celery_app
from docflow_worker.parsers import ParserRegistry, default_parser_registry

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
    registry: ParserRegistry | None = None,
    options: ParseOptions | None = None,
) -> ParseJob:
    settings = settings or get_settings()
    registry = registry or default_parser_registry()
    storage = LocalFileStorage(settings.storage_root)
    session_factory = session_factory or get_session_factory(settings)

    with session_factory() as session:
        job = load_parse_job(session, parse_job_id)
        if job.status == JobStatus.PARSED:
            return job
        if job.status not in {JobStatus.UPLOADED, JobStatus.PARSING}:
            raise ParseJobWorkerError(f"parse job is not executable: {job.status}")

        job.status = JobStatus.PARSING
        job.progress_percent = 10
        job.error_message = None
        job.document_version.document.status = DocumentStatus.PARSING
        session.commit()

        try:
            source_path = storage.resolve_path(job.document_version.storage_key)
            output_key = f"parse_jobs/{job.id}/outputs"
            output_dir = storage.resolve_path(output_key)
            output_dir.mkdir(parents=True, exist_ok=True)
            parser = registry.get_for_path(source_path)
            result = parser.parse(
                source_path,
                output_dir,
                options
                or ParseOptions(
                    title=job.document_version.document.title,
                    use_llm=load_llm_enabled(),
                ),
            )
            replace_artifacts(session, job, result, storage)
            job.status = JobStatus.PARSED
            job.progress_percent = 100
            job.document_version.document.status = DocumentStatus.PARSED
            session.commit()
            session.refresh(job)
            return job
        except Exception as exc:
            job.status = JobStatus.FAILED
            job.progress_percent = 100
            job.error_message = sanitize_error(exc, storage.root)
            job.document_version.document.status = DocumentStatus.FAILED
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


class ParseJobWorkerError(RuntimeError):
    pass
