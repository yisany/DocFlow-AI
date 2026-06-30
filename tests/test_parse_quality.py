from pathlib import Path

from docflow_api.config import Settings
from docflow_api.db import Base, Document, DocumentVersion, ParseJob
from docflow_shared import JobStatus
from docflow_worker.tasks.parse import (
    error_code_for_stage,
    process_parse_job,
    user_action_for_stage,
)
from document_parser import (
    BlockType,
    ExtractedBlock,
    ExtractedDocument,
    ParseQualityChecker,
    PipelineStage,
    QualityLevel,
    SourceLocation,
    SourceLocationKind,
)
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


def test_quality_checker_returns_all_four_levels() -> None:
    checker = ParseQualityChecker()
    located = SourceLocation(SourceLocationKind.PARAGRAPH, index=0)

    ok = checker.check(document("Normal text", located), profile="generic")
    warning = checker.check(
        ExtractedDocument(
            blocks=(
                ExtractedBlock("a", BlockType.PARAGRAPH, 0, text="A", source_location=located),
                ExtractedBlock("b", BlockType.PARAGRAPH, 1, text="B"),
            )
        ),
        profile="generic",
    )
    degraded = checker.check(document("broken Ã text", None), profile="generic")
    failed = checker.check(ExtractedDocument(blocks=()), profile="generic")

    assert ok.quality_level is QualityLevel.OK
    assert warning.quality_level is QualityLevel.WARNING
    assert degraded.quality_level is QualityLevel.DEGRADED
    assert failed.quality_level is QualityLevel.FAILED
    assert failed.failed_checks == ("empty_output",)
    assert degraded.metrics.suspicious_text_count == 1


def test_job_guide_without_headings_is_warning() -> None:
    report = ParseQualityChecker().check(
        document("Step one", SourceLocation(SourceLocationKind.PARAGRAPH, index=0)),
        profile="job-guide",
    )

    assert report.quality_level is QualityLevel.WARNING
    assert "job_guide_headings_missing" in report.warnings


def test_all_pipeline_stages_have_controlled_error_mappings() -> None:
    for stage in PipelineStage:
        assert error_code_for_stage(stage)
        assert user_action_for_stage(stage).value in {
            "reupload_file",
            "change_profile",
            "retry_later",
            "contact_admin",
        }


def test_worker_persists_quality_report_and_json_artifact(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    job_id = seed_text_job(session_factory, tmp_path, "A useful paragraph")

    process_parse_job(
        job_id,
        session_factory=session_factory,
        settings=Settings(storage_root=tmp_path, _env_file=None),
    )

    with session_factory() as session:
        job = session.get(ParseJob, job_id)
        assert job is not None
        assert job.status == JobStatus.DONE
        assert job.quality_report["quality_level"] == "ok"
        assert any(artifact.filename == "parse_quality.json" for artifact in job.artifacts)


def test_worker_persists_failed_quality_without_artifacts(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    job_id = seed_text_job(session_factory, tmp_path, "")

    process_parse_job(
        job_id,
        session_factory=session_factory,
        settings=Settings(storage_root=tmp_path, _env_file=None),
    )

    with session_factory() as session:
        job = session.get(ParseJob, job_id)
        assert job is not None
        assert job.status == JobStatus.FAIL
        assert job.quality_report["quality_level"] == "failed"
        assert job.pipeline_error["code"] == "parse_quality_failed"
        assert job.artifacts == []


def test_worker_distinguishes_checker_exception(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    job_id = seed_text_job(session_factory, tmp_path, "A useful paragraph")

    process_parse_job(
        job_id,
        session_factory=session_factory,
        settings=Settings(storage_root=tmp_path, _env_file=None),
        quality_checker=FailingQualityChecker(),
    )

    with session_factory() as session:
        job = session.get(ParseJob, job_id)
        assert job is not None
        assert job.status == JobStatus.FAIL
        assert job.quality_report is None
        assert job.pipeline_error["stage"] == "quality_check_failed"
        assert job.pipeline_error["code"] == "quality_checker_exception"


def document(text: str, location: SourceLocation | None) -> ExtractedDocument:
    return ExtractedDocument(
        blocks=(
            ExtractedBlock(
                "paragraph-0",
                BlockType.PARAGRAPH,
                0,
                text=text,
                source_location=location,
            ),
        )
    )


class FailingQualityChecker(ParseQualityChecker):
    def check(
        self,
        document: ExtractedDocument,
        *,
        profile: str,
        source_document: ExtractedDocument | None = None,
    ):
        raise RuntimeError("checker internals failed")


def create_session_factory() -> sessionmaker[Session]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)


def seed_text_job(
    session_factory: sessionmaker[Session], storage_root: Path, content: str
) -> str:
    source_path = storage_root / "documents" / "manual.txt"
    source_path.parent.mkdir(parents=True, exist_ok=True)
    source_path.write_text(content, encoding="utf-8")
    with session_factory() as session:
        document_model = Document(title="Manual")
        version = DocumentVersion(
            version_number=1,
            original_filename="manual.txt",
            storage_key="documents/manual.txt",
            file_size_bytes=source_path.stat().st_size,
        )
        job = ParseJob(status=JobStatus.UPLOADED)
        version.parse_jobs.append(job)
        document_model.versions.append(version)
        session.add(document_model)
        session.commit()
        return job.id
