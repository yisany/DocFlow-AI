from pathlib import Path
from uuid import uuid4

from docflow_shared import DocumentStatus
from docflow_storage import LocalFileStorage
from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session, selectinload

from docflow_api.config import Settings
from docflow_api.db import Document, DocumentVersion
from docflow_api.upload_validation import UploadValidationError, validate_docx_upload


class DocumentServiceError(ValueError):
    pass


def create_document_from_upload(
    session: Session,
    *,
    filename: str | None,
    content: bytes,
    content_type: str | None,
    settings: Settings,
) -> Document:
    try:
        upload = validate_docx_upload(filename, len(content), settings.max_upload_bytes)
    except UploadValidationError as exc:
        raise DocumentServiceError(str(exc)) from exc

    storage = LocalFileStorage(settings.storage_root)
    document = Document(
        title=Path(upload.filename).stem,
        status=DocumentStatus.UPLOADED,
    )
    session.add(document)
    session.flush()

    storage_key = f"documents/{document.id}/versions/1/{uuid4()}_{upload.filename}"
    storage.write_bytes(storage_key, content)
    version = DocumentVersion(
        document_id=document.id,
        version_number=1,
        original_filename=upload.filename,
        storage_key=storage_key,
        file_size_bytes=upload.size_bytes,
        content_type=content_type,
    )
    session.add(version)
    session.commit()
    session.refresh(document)
    return get_document(session, document.id) or document


def list_documents(session: Session, *, page: int, page_size: int) -> tuple[list[Document], int]:
    offset = (page - 1) * page_size
    total = session.scalar(select(func.count()).select_from(Document)) or 0
    documents = list(
        session.scalars(
            document_query()
            .order_by(Document.created_at.desc(), Document.id.desc())
            .offset(offset)
            .limit(page_size)
        )
    )
    return documents, total


def get_document(session: Session, document_id: str) -> Document | None:
    return session.scalar(document_query().where(Document.id == document_id))


def document_query() -> Select[tuple[Document]]:
    return select(Document).options(selectinload(Document.versions))


def latest_version(document: Document) -> DocumentVersion | None:
    if not document.versions:
        return None
    return max(document.versions, key=lambda version: version.version_number)
