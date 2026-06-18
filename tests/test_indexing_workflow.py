from pathlib import Path

import pytest
from docflow_api.db import Base, Document, DocumentVersion, ParseArtifact, ParseJob
from docflow_api.services.indexing_workflow import (
    IndexingWorkflowError,
    select_indexable_artifact,
)
from docflow_shared import ArtifactKind, JobStatus
from docflow_storage import LocalFileStorage
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


def test_select_indexable_artifact_returns_latest_markdown(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    storage = LocalFileStorage(tmp_path)
    version_id = seed_version_with_artifact(session_factory, storage)

    with session_factory() as session:
        artifact_path = select_indexable_artifact(
            session,
            document_version_id=version_id,
            storage=storage,
        )

    assert artifact_path.name == "manual.md"
    assert artifact_path.read_text(encoding="utf-8") == "# Manual"


def test_select_indexable_artifact_prefers_ragflow_markdown(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    storage = LocalFileStorage(tmp_path)
    version_id = seed_version_with_readme_artifacts(session_factory, storage)

    with session_factory() as session:
        artifact_path = select_indexable_artifact(
            session,
            document_version_id=version_id,
            storage=storage,
        )

    assert artifact_path.name == "MDU-006_螺旋风管安装.ragflow.md"
    assert artifact_path.read_text(encoding="utf-8") == "# RAGFlow"


def test_select_indexable_artifact_rejects_missing_version(tmp_path: Path) -> None:
    session_factory = create_session_factory()

    with session_factory() as session:
        with pytest.raises(IndexingWorkflowError, match="document version not found"):
            select_indexable_artifact(
                session,
                document_version_id="missing",
                storage=LocalFileStorage(tmp_path),
            )


def test_select_indexable_artifact_rejects_unparsed_version(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    version_id = seed_version_without_parsed_job(session_factory)

    with session_factory() as session:
        with pytest.raises(IndexingWorkflowError, match="no parsed job"):
            select_indexable_artifact(
                session,
                document_version_id=version_id,
                storage=LocalFileStorage(tmp_path),
            )


def test_select_indexable_artifact_rejects_missing_markdown(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    version_id = seed_version_without_markdown(session_factory)

    with session_factory() as session:
        with pytest.raises(IndexingWorkflowError, match="no markdown artifact"):
            select_indexable_artifact(
                session,
                document_version_id=version_id,
                storage=LocalFileStorage(tmp_path),
            )


def create_session_factory() -> sessionmaker[Session]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)


def seed_version_with_artifact(
    session_factory: sessionmaker[Session],
    storage: LocalFileStorage,
) -> str:
    storage.write_bytes("parse_jobs/job-1/manual.md", b"# Manual")
    with session_factory() as session:
        version = base_version()
        job = ParseJob(status=JobStatus.PARSED, progress_percent=100)
        job.artifacts.append(
            ParseArtifact(
                artifact_kind=ArtifactKind.MARKDOWN,
                filename="manual.md",
                storage_key="parse_jobs/job-1/manual.md",
                file_size_bytes=8,
                content_type="text/markdown",
            )
        )
        version.parse_jobs.append(job)
        document = Document(title="Manual")
        document.versions.append(version)
        session.add(document)
        session.commit()
        return version.id


def seed_version_with_readme_artifacts(
    session_factory: sessionmaker[Session],
    storage: LocalFileStorage,
) -> str:
    storage.write_bytes("parse_jobs/job-1/MDU-006_螺旋风管安装.md", b"# Readme")
    storage.write_bytes("parse_jobs/job-1/MDU-006_螺旋风管安装.ragflow.md", b"# RAGFlow")
    with session_factory() as session:
        version = base_version()
        job = ParseJob(status=JobStatus.PARSED, progress_percent=100)
        job.artifacts.extend(
            [
                ParseArtifact(
                    artifact_kind=ArtifactKind.MARKDOWN,
                    filename="MDU-006_螺旋风管安装.md",
                    storage_key="parse_jobs/job-1/MDU-006_螺旋风管安装.md",
                    file_size_bytes=8,
                    content_type="text/markdown",
                ),
                ParseArtifact(
                    artifact_kind=ArtifactKind.MARKDOWN,
                    filename="MDU-006_螺旋风管安装.ragflow.md",
                    storage_key="parse_jobs/job-1/MDU-006_螺旋风管安装.ragflow.md",
                    file_size_bytes=9,
                    content_type="text/markdown",
                ),
            ]
        )
        version.parse_jobs.append(job)
        document = Document(title="Manual")
        document.versions.append(version)
        session.add(document)
        session.commit()
        return version.id


def seed_version_without_parsed_job(session_factory: sessionmaker[Session]) -> str:
    with session_factory() as session:
        version = base_version()
        version.parse_jobs.append(ParseJob(status=JobStatus.PARSING, progress_percent=50))
        document = Document(title="Manual")
        document.versions.append(version)
        session.add(document)
        session.commit()
        return version.id


def seed_version_without_markdown(session_factory: sessionmaker[Session]) -> str:
    with session_factory() as session:
        version = base_version()
        job = ParseJob(status=JobStatus.PARSED, progress_percent=100)
        job.artifacts.append(
            ParseArtifact(
                artifact_kind=ArtifactKind.JSON,
                filename="manifest.json",
                storage_key="parse_jobs/job-1/manifest.json",
                file_size_bytes=2,
            )
        )
        version.parse_jobs.append(job)
        document = Document(title="Manual")
        document.versions.append(version)
        session.add(document)
        session.commit()
        return version.id


def base_version() -> DocumentVersion:
    return DocumentVersion(
        version_number=1,
        original_filename="manual.docx",
        storage_key="documents/manual.docx",
        file_size_bytes=100,
    )
