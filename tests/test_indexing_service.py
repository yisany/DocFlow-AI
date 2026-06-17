import pytest
from docflow_api.config import Settings
from docflow_api.db import Base, Document, DocumentVersion
from docflow_api.services.indexing_records import (
    IndexingRecordServiceError,
    create_indexing_record,
    list_indexing_records_for_version,
    require_default_dataset_id,
    update_indexing_record_status,
)
from docflow_shared import IndexingStatus
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


def test_require_default_dataset_id_raises_when_missing() -> None:
    settings = Settings(ragflow_default_dataset_id="", _env_file=None)

    with pytest.raises(IndexingRecordServiceError, match="DEFAULT_DATASET_ID"):
        require_default_dataset_id(settings)


def test_require_default_dataset_id_returns_trimmed_value() -> None:
    settings = Settings(ragflow_default_dataset_id=" dataset-1 ", _env_file=None)

    assert require_default_dataset_id(settings) == "dataset-1"


def test_create_and_list_indexing_records() -> None:
    session_factory = create_session_factory()
    version_id = seed_document_version(session_factory)

    with session_factory() as session:
        record = create_indexing_record(
            session,
            document_version_id=version_id,
            ragflow_dataset_id="dataset-1",
            external_status_snapshot={"status": "created"},
        )
        records = list_indexing_records_for_version(session, version_id)

        assert record.status == IndexingStatus.PENDING
        assert record.ragflow_dataset_id == "dataset-1"
        assert len(records) == 1
        assert records[0].id == record.id


def test_create_indexing_record_rejects_missing_document_version() -> None:
    session_factory = create_session_factory()

    with session_factory() as session:
        with pytest.raises(IndexingRecordServiceError, match="document version not found"):
            create_indexing_record(
                session,
                document_version_id="missing",
                ragflow_dataset_id="dataset-1",
            )


def test_update_indexing_record_status() -> None:
    session_factory = create_session_factory()
    version_id = seed_document_version(session_factory)

    with session_factory() as session:
        record = create_indexing_record(
            session,
            document_version_id=version_id,
            ragflow_dataset_id="dataset-1",
        )
        updated = update_indexing_record_status(
            session,
            record.id,
            status=IndexingStatus.READY,
            ragflow_document_id="doc-1",
            ragflow_job_id="job-1",
            external_status="GREEN",
            external_status_snapshot={"status": "GREEN", "progress": 1.0},
        )

        assert updated.status == IndexingStatus.READY
        assert updated.ragflow_document_id == "doc-1"
        assert updated.ragflow_job_id == "job-1"
        assert updated.external_status == "GREEN"
        assert updated.external_status_snapshot == {"status": "GREEN", "progress": 1.0}
        assert updated.error_message is None


def test_update_indexing_record_status_raises_when_missing() -> None:
    session_factory = create_session_factory()

    with session_factory() as session:
        with pytest.raises(IndexingRecordServiceError, match="indexing record not found"):
            update_indexing_record_status(
                session,
                "missing",
                status=IndexingStatus.FAILED,
            )


def create_session_factory() -> sessionmaker[Session]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)


def seed_document_version(session_factory: sessionmaker[Session]) -> str:
    with session_factory() as session:
        document = Document(title="Manual")
        version = DocumentVersion(
            version_number=1,
            original_filename="manual.docx",
            storage_key="documents/manual.docx",
            file_size_bytes=100,
        )
        document.versions.append(version)
        session.add(document)
        session.commit()
        return version.id
