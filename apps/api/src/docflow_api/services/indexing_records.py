from typing import Any

from docflow_shared import IndexingStatus
from sqlalchemy import select
from sqlalchemy.orm import Session

from docflow_api.config import Settings
from docflow_api.db import DocumentVersion, IndexingRecord


class IndexingRecordServiceError(ValueError):
    pass


def require_default_dataset_id(settings: Settings) -> str:
    dataset_id = settings.ragflow_default_dataset_id.strip()
    if not dataset_id:
        raise IndexingRecordServiceError("DOCFLOW_RAGFLOW_DEFAULT_DATASET_ID is required")
    return dataset_id


def create_indexing_record(
    session: Session,
    *,
    document_version_id: str,
    ragflow_dataset_id: str,
    status: IndexingStatus = IndexingStatus.PENDING,
    ragflow_document_id: str | None = None,
    ragflow_job_id: str | None = None,
    external_status: str | None = None,
    external_status_snapshot: dict[str, Any] | None = None,
    error_message: str | None = None,
) -> IndexingRecord:
    if session.get(DocumentVersion, document_version_id) is None:
        raise IndexingRecordServiceError("document version not found")

    record = IndexingRecord(
        document_version_id=document_version_id,
        status=status,
        ragflow_dataset_id=ragflow_dataset_id,
        ragflow_document_id=ragflow_document_id,
        ragflow_job_id=ragflow_job_id,
        external_status=external_status,
        external_status_snapshot=external_status_snapshot,
        error_message=error_message,
    )
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


def list_indexing_records_for_version(
    session: Session,
    document_version_id: str,
) -> list[IndexingRecord]:
    return list(
        session.scalars(
            select(IndexingRecord)
            .where(IndexingRecord.document_version_id == document_version_id)
            .order_by(IndexingRecord.created_at, IndexingRecord.id)
        )
    )


def update_indexing_record_status(
    session: Session,
    record_id: str,
    *,
    status: IndexingStatus,
    ragflow_document_id: str | None = None,
    ragflow_job_id: str | None = None,
    external_status: str | None = None,
    external_status_snapshot: dict[str, Any] | None = None,
    error_message: str | None = None,
) -> IndexingRecord:
    record = session.get(IndexingRecord, record_id)
    if record is None:
        raise IndexingRecordServiceError("indexing record not found")

    record.status = status
    if ragflow_document_id is not None:
        record.ragflow_document_id = ragflow_document_id
    if ragflow_job_id is not None:
        record.ragflow_job_id = ragflow_job_id
    if external_status is not None:
        record.external_status = external_status
    if external_status_snapshot is not None:
        record.external_status_snapshot = external_status_snapshot
    record.error_message = error_message
    session.commit()
    session.refresh(record)
    return record
