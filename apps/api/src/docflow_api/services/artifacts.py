from docflow_storage import LocalFileStorage, StorageError
from sqlalchemy import select
from sqlalchemy.orm import Session

from docflow_api.config import Settings
from docflow_api.db import Document, DocumentVersion, ParseArtifact, ParseJob


class ArtifactServiceError(ValueError):
    pass


def list_document_artifacts(session: Session, document_id: str) -> list[ParseArtifact] | None:
    if session.get(Document, document_id) is None:
        return None
    return list(
        session.scalars(
            select(ParseArtifact)
            .join(ParseJob, ParseArtifact.parse_job_id == ParseJob.id)
            .join(DocumentVersion, ParseJob.document_version_id == DocumentVersion.id)
            .where(DocumentVersion.document_id == document_id)
            .order_by(ParseArtifact.created_at.asc(), ParseArtifact.id.asc())
        )
    )


def get_artifact(session: Session, artifact_id: str) -> ParseArtifact | None:
    return session.get(ParseArtifact, artifact_id)


def read_artifact_bytes(
    artifact: ParseArtifact,
    settings: Settings,
) -> bytes:
    storage = LocalFileStorage(settings.storage_root)
    try:
        path = storage.resolve_path(artifact.storage_key)
    except StorageError as exc:
        raise ArtifactServiceError(str(exc)) from exc
    if not path.is_file():
        raise FileNotFoundError(artifact.storage_key)
    return path.read_bytes()
