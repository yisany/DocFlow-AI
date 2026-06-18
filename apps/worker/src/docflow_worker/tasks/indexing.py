from collections.abc import Callable
from typing import Protocol

from docflow_api.config import Settings, get_settings
from docflow_api.db import IndexingRecord, get_session_factory
from docflow_api.services.indexing_records import (
    create_indexing_record,
    mark_previous_document_records_superseded,
    prepare_indexing_retry,
    require_default_dataset_id,
    update_indexing_record_status,
)
from docflow_api.services.indexing_workflow import select_indexable_artifact
from docflow_shared import IndexingStatus
from docflow_storage import LocalFileStorage
from ragflow_client import HttpxRagflowClient, RagflowClientError, RagflowSettings
from sqlalchemy.orm import Session, sessionmaker

from docflow_worker.celery_app import celery_app

SessionFactory = sessionmaker[Session] | Callable[[], Session]


class IndexingClient(Protocol):
    def upload_document(self, dataset_id: str, file_path, **kwargs):
        ...

    def start_parsing(self, dataset_id: str, document_ids: list[str]) -> None:
        ...

    def get_document(self, dataset_id: str, document_id: str):
        ...

    def close(self) -> None:
        ...


@celery_app.task(name="docflow.index_document")
def index_document_task(document_version_id: str) -> str:
    record = process_document_indexing(document_version_id)
    return record.id


@celery_app.task(name="docflow.submit_indexing_record")
def submit_indexing_record_task(indexing_record_id: str) -> str:
    record = submit_existing_indexing_record(indexing_record_id)
    schedule_follow_up_indexing_sync(record)
    return record.id


@celery_app.task(name="docflow.sync_indexing_record")
def sync_indexing_record_task(indexing_record_id: str) -> str:
    record = sync_indexing_record(indexing_record_id)
    schedule_follow_up_indexing_sync(record)
    return record.id


@celery_app.task(name="docflow.retry_indexing_record")
def retry_indexing_record_task(indexing_record_id: str) -> str:
    record = retry_indexing_record(indexing_record_id)
    schedule_follow_up_indexing_sync(record)
    return record.id


@celery_app.task(name="docflow.replace_document_version_indexing")
def replace_document_version_indexing_task(document_version_id: str) -> str:
    record = replace_document_version_indexing(document_version_id)
    schedule_follow_up_indexing_sync(record)
    return record.id


def process_document_indexing(
    document_version_id: str,
    *,
    session_factory: SessionFactory | None = None,
    settings: Settings | None = None,
    client: IndexingClient | None = None,
) -> IndexingRecord:
    settings = settings or get_settings()
    session_factory = session_factory or get_session_factory(settings)
    storage = LocalFileStorage(settings.storage_root)
    owns_client = client is None
    client = client or default_ragflow_client()

    with session_factory() as session:
        dataset_id = require_default_dataset_id(settings)
        record = create_indexing_record(
            session,
            document_version_id=document_version_id,
            ragflow_dataset_id=dataset_id,
            status=IndexingStatus.SUBMITTING,
        )
        return submit_indexing_record(
            session,
            record=record,
            storage=storage,
            client=client,
            close_client=owns_client,
        )


def retry_indexing_record(
    indexing_record_id: str,
    *,
    session_factory: SessionFactory | None = None,
    settings: Settings | None = None,
    client: IndexingClient | None = None,
) -> IndexingRecord:
    settings = settings or get_settings()
    session_factory = session_factory or get_session_factory(settings)
    storage = LocalFileStorage(settings.storage_root)
    owns_client = client is None
    client = client or default_ragflow_client()

    with session_factory() as session:
        record = prepare_indexing_retry(session, indexing_record_id)
        return submit_indexing_record(
            session,
            record=record,
            storage=storage,
            client=client,
            close_client=owns_client,
        )


def submit_existing_indexing_record(
    indexing_record_id: str,
    *,
    session_factory: SessionFactory | None = None,
    settings: Settings | None = None,
    client: IndexingClient | None = None,
) -> IndexingRecord:
    settings = settings or get_settings()
    session_factory = session_factory or get_session_factory(settings)
    storage = LocalFileStorage(settings.storage_root)
    owns_client = client is None
    client = client or default_ragflow_client()

    with session_factory() as session:
        record = session.get(IndexingRecord, indexing_record_id)
        if record is None:
            raise IndexingWorkerError("indexing record not found")
        return submit_indexing_record(
            session,
            record=record,
            storage=storage,
            client=client,
            close_client=owns_client,
        )


def replace_document_version_indexing(
    document_version_id: str,
    *,
    session_factory: SessionFactory | None = None,
    settings: Settings | None = None,
    client: IndexingClient | None = None,
) -> IndexingRecord:
    settings = settings or get_settings()
    session_factory = session_factory or get_session_factory(settings)
    storage = LocalFileStorage(settings.storage_root)
    owns_client = client is None
    client = client or default_ragflow_client()

    with session_factory() as session:
        dataset_id = require_default_dataset_id(settings)
        record = create_indexing_record(
            session,
            document_version_id=document_version_id,
            ragflow_dataset_id=dataset_id,
            status=IndexingStatus.SUBMITTING,
        )
        record = submit_indexing_record(
            session,
            record=record,
            storage=storage,
            client=client,
            close_client=owns_client,
        )
        if record.status == IndexingStatus.PARSING:
            mark_previous_document_records_superseded(
                session,
                document_version_id=document_version_id,
                replacement_record_id=record.id,
            )
            session.refresh(record)
        return record


def submit_indexing_record(
    session: Session,
    *,
    record: IndexingRecord,
    storage: LocalFileStorage,
    client: IndexingClient,
    close_client: bool,
) -> IndexingRecord:
    try:
        artifact_path = select_indexable_artifact(
            session,
            document_version_id=record.document_version_id,
            storage=storage,
        )
        remote_document = client.upload_document(record.ragflow_dataset_id, artifact_path)
        client.start_parsing(record.ragflow_dataset_id, [remote_document.id])
        return update_indexing_record_status(
            session,
            record.id,
            status=IndexingStatus.PARSING,
            ragflow_document_id=remote_document.id,
            external_status=remote_document.status,
            external_status_snapshot=document_snapshot(remote_document),
        )
    except Exception as exc:
        return update_indexing_record_status(
            session,
            record.id,
            status=IndexingStatus.FAILED,
            error_message=sanitize_indexing_error(exc),
        )
    finally:
        if close_client:
            client.close()


def sync_indexing_record(
    indexing_record_id: str,
    *,
    session_factory: SessionFactory | None = None,
    settings: Settings | None = None,
    client: IndexingClient | None = None,
) -> IndexingRecord:
    settings = settings or get_settings()
    session_factory = session_factory or get_session_factory(settings)
    owns_client = client is None
    client = client or default_ragflow_client()

    with session_factory() as session:
        record = session.get(IndexingRecord, indexing_record_id)
        if record is None:
            raise IndexingWorkerError("indexing record not found")
        if not record.ragflow_document_id:
            raise IndexingWorkerError("indexing record has no RAGFlow document id")

        try:
            remote_document = client.get_document(
                record.ragflow_dataset_id,
                record.ragflow_document_id,
            )
            return update_indexing_record_status(
                session,
                record.id,
                status=status_from_remote_document(remote_document.status),
                external_status=remote_document.status,
                external_status_snapshot=document_snapshot(remote_document),
                error_message=(
                    None
                    if status_from_remote_document(remote_document.status) != IndexingStatus.FAILED
                    else "RAGFlow document failed"
                ),
            )
        finally:
            if owns_client:
                client.close()


def status_from_remote_document(status: str) -> IndexingStatus:
    if status in {"GREEN", "DONE"}:
        return IndexingStatus.READY
    if status in {"RED", "FAIL", "FAILED"}:
        return IndexingStatus.FAILED
    return IndexingStatus.INDEXING


def schedule_follow_up_indexing_sync(record: IndexingRecord, *, countdown: int = 10) -> None:
    if record.status not in {IndexingStatus.PARSING, IndexingStatus.INDEXING}:
        return
    if not record.ragflow_document_id:
        return
    sync_indexing_record_task.apply_async(args=[record.id], countdown=countdown)


def document_snapshot(document) -> dict:
    return {
        "id": document.id,
        "name": document.name,
        "status": document.status,
        "chunk_count": document.chunk_count,
        "progress": document.progress,
    }


def default_ragflow_client() -> HttpxRagflowClient:
    return HttpxRagflowClient(RagflowSettings())


def sanitize_indexing_error(exc: Exception) -> str:
    if isinstance(exc, RagflowClientError):
        message = str(exc)
    else:
        message = f"{type(exc).__name__}: {exc}"
    return message[:500]


class IndexingWorkerError(RuntimeError):
    pass
