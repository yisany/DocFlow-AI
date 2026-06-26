from collections.abc import Callable
from typing import Any

from docflow_shared import DocumentStatus, IndexingStatus
from sqlalchemy import select
from sqlalchemy.orm import Session

from docflow_api.config import Settings
from docflow_api.db import DocumentVersion, IndexingRecord

MAX_INDEXING_RETRY_COUNT = 3
EnqueueIndexingRecord = Callable[[str], object]

ACTIVE_INDEXING_STATUSES = frozenset(
    {
        IndexingStatus.UNSTART,
        IndexingStatus.RUNNING,
    }
)


class IndexingRecordServiceError(ValueError):
    pass


class IndexingRecordDispatchError(RuntimeError):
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
    status: IndexingStatus = IndexingStatus.UNSTART,
    ragflow_document_id: str | None = None,
    ragflow_job_id: str | None = None,
    external_status: str | None = None,
    external_status_snapshot: dict[str, Any] | None = None,
    error_message: str | None = None,
) -> IndexingRecord:
    document_version = session.get(DocumentVersion, document_version_id)
    if document_version is None:
        raise IndexingRecordServiceError("document version not found")

    record = IndexingRecord(
        document_version=document_version,
        status=status,
        ragflow_dataset_id=ragflow_dataset_id,
        ragflow_document_id=ragflow_document_id,
        ragflow_job_id=ragflow_job_id,
        external_status=external_status,
        external_status_snapshot=external_status_snapshot,
        error_message=error_message,
    )
    session.add(record)
    update_document_status_for_indexing_record(record, status)
    session.commit()
    session.refresh(record)
    return record


def create_indexing_request(
    session: Session,
    *,
    document_version_id: str,
    ragflow_dataset_id: str,
    enqueue_indexing_record: EnqueueIndexingRecord,
) -> IndexingRecord:
    if session.get(DocumentVersion, document_version_id) is None:
        raise IndexingRecordServiceError("document version not found")

    current_record = find_current_indexing_record(session, document_version_id)
    if current_record is not None and current_record.status != IndexingStatus.FAIL:
        return current_record
    if current_record is not None:
        current_record.is_current = False
        session.commit()

    record = create_indexing_record(
        session,
        document_version_id=document_version_id,
        ragflow_dataset_id=ragflow_dataset_id,
        status=IndexingStatus.RUNNING,
    )
    try:
        enqueue_indexing_record(record.id)
    except Exception as exc:
        record.status = IndexingStatus.FAIL
        update_document_status_for_indexing_record(record, IndexingStatus.FAIL)
        record.error_message = sanitize_dispatch_error(exc)
        session.commit()
        session.refresh(record)
        raise IndexingRecordDispatchError(record.error_message) from exc
    return record


def retry_indexing_request(
    session: Session,
    *,
    indexing_record_id: str,
    enqueue_indexing_record: EnqueueIndexingRecord,
) -> IndexingRecord:
    record = prepare_indexing_retry(session, indexing_record_id)
    try:
        enqueue_indexing_record(record.id)
    except Exception as exc:
        record.status = IndexingStatus.FAIL
        update_document_status_for_indexing_record(record, IndexingStatus.FAIL)
        record.error_message = sanitize_dispatch_error(exc)
        session.commit()
        session.refresh(record)
        raise IndexingRecordDispatchError(record.error_message) from exc
    return record


def find_current_indexing_record(
    session: Session,
    document_version_id: str,
) -> IndexingRecord | None:
    return session.scalar(
        select(IndexingRecord)
        .where(
            IndexingRecord.document_version_id == document_version_id,
            IndexingRecord.is_current.is_(True),
            IndexingRecord.status.in_([*ACTIVE_INDEXING_STATUSES, IndexingStatus.DONE]),
        )
        .order_by(IndexingRecord.created_at.desc(), IndexingRecord.id.desc())
    )


def can_retry_indexing_record(record: IndexingRecord) -> bool:
    return (
        record.status == IndexingStatus.FAIL
        and record.retry_count < MAX_INDEXING_RETRY_COUNT
    )


def prepare_indexing_retry(session: Session, record_id: str) -> IndexingRecord:
    record = session.get(IndexingRecord, record_id)
    if record is None:
        raise IndexingRecordServiceError("indexing record not found")
    if record.status != IndexingStatus.FAIL:
        raise IndexingRecordServiceError("only failed indexing records can be retried")
    if record.retry_count >= MAX_INDEXING_RETRY_COUNT:
        raise IndexingRecordServiceError("indexing retry limit exceeded")

    record.status = IndexingStatus.RUNNING
    record.retry_count += 1
    record.ragflow_document_id = None
    record.ragflow_job_id = None
    record.external_status = None
    record.external_status_snapshot = None
    record.error_message = None
    record.is_current = True
    record.replaced_by_record_id = None
    session.commit()
    session.refresh(record)
    return record


def sanitize_dispatch_error(exc: Exception) -> str:
    return f"{type(exc).__name__}: {exc}"[:500]


def mark_previous_document_records_superseded(
    session: Session,
    *,
    document_version_id: str,
    replacement_record_id: str,
) -> list[IndexingRecord]:
    replacement = session.get(IndexingRecord, replacement_record_id)
    version = session.get(DocumentVersion, document_version_id)
    if replacement is None:
        raise IndexingRecordServiceError("replacement indexing record not found")
    if version is None:
        raise IndexingRecordServiceError("document version not found")
    if replacement.document_version_id != document_version_id:
        raise IndexingRecordServiceError("replacement record does not belong to document version")

    records = list(
        session.scalars(
            select(IndexingRecord)
            .join(DocumentVersion)
            .where(
                DocumentVersion.document_id == version.document_id,
                IndexingRecord.id != replacement_record_id,
                IndexingRecord.is_current.is_(True),
            )
            .order_by(IndexingRecord.created_at, IndexingRecord.id)
        )
    )
    for record in records:
        record.status = IndexingStatus.CANCEL
        record.is_current = False
        record.replaced_by_record_id = replacement_record_id
    replacement.is_current = True
    session.commit()
    for record in records:
        session.refresh(record)
    session.refresh(replacement)
    return records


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
    update_document_status_for_indexing_record(record, status)
    if status == IndexingStatus.CANCEL:
        record.is_current = False
    session.commit()
    session.refresh(record)
    return record


def update_document_status_for_indexing_record(
    record: IndexingRecord,
    status: IndexingStatus,
) -> None:
    document = record.document_version.document
    if status == IndexingStatus.RUNNING:
        document.status = DocumentStatus.PROCESSING
    elif status == IndexingStatus.DONE:
        document.status = DocumentStatus.COMPLETED
    elif status == IndexingStatus.FAIL:
        document.status = DocumentStatus.PROCESS_FAIL
