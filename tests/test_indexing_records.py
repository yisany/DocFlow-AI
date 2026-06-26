from docflow_api.db import Base, Document, DocumentVersion, IndexingRecord
from docflow_shared import IndexingStatus
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker


def test_document_version_indexing_records_relationship_round_trip() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)

    with session_factory() as session:
        document = Document(title="Manual")
        version = DocumentVersion(
            version_number=1,
            original_filename="manual.docx",
            storage_key="documents/manual.docx",
            file_size_bytes=100,
        )
        record = IndexingRecord(
            status=IndexingStatus.UNSTART,
            ragflow_dataset_id="dataset-1",
            ragflow_document_id="ragflow-doc-1",
            external_status="YELLOW",
            external_status_snapshot={"status": "YELLOW", "progress": 0.5},
        )
        version.indexing_records.append(record)
        document.versions.append(version)
        session.add(document)
        session.commit()

        loaded = session.scalars(select(DocumentVersion)).one()

        assert loaded.indexing_records[0].status == IndexingStatus.UNSTART
        assert loaded.indexing_records[0].ragflow_dataset_id == "dataset-1"
        assert loaded.indexing_records[0].ragflow_document_id == "ragflow-doc-1"
        assert loaded.indexing_records[0].external_status_snapshot == {
            "status": "YELLOW",
            "progress": 0.5,
        }
        assert loaded.indexing_records[0].retry_count == 0
        assert loaded.indexing_records[0].is_current is True
        assert loaded.indexing_records[0].replaced_by_record_id is None

    engine.dispose()
