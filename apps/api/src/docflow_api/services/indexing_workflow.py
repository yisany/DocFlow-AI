from pathlib import Path

from docflow_shared import ArtifactKind, JobStatus
from docflow_storage import LocalFileStorage
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from docflow_api.db import DocumentVersion, ParseJob


class IndexingWorkflowError(ValueError):
    pass


def select_indexable_artifact(
    session: Session,
    *,
    document_version_id: str,
    storage: LocalFileStorage,
) -> Path:
    version = session.scalar(
        select(DocumentVersion)
        .where(DocumentVersion.id == document_version_id)
        .options(selectinload(DocumentVersion.parse_jobs).selectinload(ParseJob.artifacts))
    )
    if version is None:
        raise IndexingWorkflowError("document version not found")

    parsed_jobs = [job for job in version.parse_jobs if job.status == JobStatus.PARSED]
    if not parsed_jobs:
        raise IndexingWorkflowError("document version has no parsed job")

    latest_job = max(parsed_jobs, key=lambda job: job.created_at)
    markdown_artifacts = [
        artifact
        for artifact in latest_job.artifacts
        if artifact.artifact_kind == ArtifactKind.MARKDOWN
    ]
    if not markdown_artifacts:
        raise IndexingWorkflowError("parsed job has no markdown artifact")

    artifact = next(
        (
            markdown_artifact
            for markdown_artifact in markdown_artifacts
            if markdown_artifact.filename.endswith(".ragflow.md")
        ),
        markdown_artifacts[0],
    )
    artifact_path = storage.resolve_path(artifact.storage_key)
    if not artifact_path.is_file():
        raise IndexingWorkflowError("markdown artifact file not found")
    return artifact_path
