from pathlib import Path

from docflow_api.config import Settings
from docflow_api.db import Base, Document, DocumentVersion, ParseJob
from docflow_shared import ArtifactKind, DocumentStatus, JobStatus
from docflow_worker.tasks.parse import process_parse_job
from document_parser import ParseOptions, ParseResult
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


class FakeParser:
    parser_id = "fake-docx"
    supported_extensions = frozenset({".docx"})

    def __init__(self) -> None:
        self.last_options: ParseOptions | None = None

    def supports(self, source_path: Path) -> bool:
        return source_path.suffix.lower() == ".docx"

    def parse(self, source_path: Path, output_dir: Path, options: ParseOptions) -> ParseResult:
        self.last_options = options
        output_dir.mkdir(parents=True, exist_ok=True)
        markdown = output_dir / "manual.md"
        markdown.write_text("# Parsed", encoding="utf-8")
        manifest = output_dir / "manifest.json"
        manifest.write_text("{}", encoding="utf-8")
        return ParseResult(
            extractor_id=self.parser_id,
            source_path=source_path,
            output_dir=output_dir,
            primary_markdown=markdown,
            artifacts=(manifest,),
        )


class FailingParser(FakeParser):
    def parse(self, source_path: Path, output_dir: Path, options: ParseOptions) -> ParseResult:
        raise RuntimeError(f"failed to parse {source_path}")


class FakeRegistry:
    def __init__(self, parser: FakeParser) -> None:
        self.parser = parser

    def get_for_path(self, source_path: Path) -> FakeParser:
        return self.parser


def test_process_parse_job_marks_job_parsed_and_registers_artifacts(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    settings = Settings(storage_root=tmp_path, _env_file=None)
    job_id = seed_parse_job(session_factory, tmp_path)
    parser = FakeParser()

    process_parse_job(
        job_id,
        session_factory=session_factory,
        settings=settings,
        registry=FakeRegistry(parser),
        options=ParseOptions(use_llm=False),
    )

    assert parser.last_options is not None
    assert parser.last_options.use_llm is False

    with session_factory() as session:
        job = session.get(ParseJob, job_id)
        assert job is not None
        assert job.status == JobStatus.DONE
        assert job.progress_percent == 100
        assert job.document_version.document.status == DocumentStatus.PARSED
        assert {artifact.artifact_kind for artifact in job.artifacts} == {
            ArtifactKind.MARKDOWN,
            ArtifactKind.JSON,
        }
        assert all(
            artifact.storage_key.startswith(f"parse_jobs/{job_id}/")
            for artifact in job.artifacts
        )


def test_process_parse_job_enables_llm_from_environment(tmp_path: Path, monkeypatch) -> None:
    session_factory = create_session_factory()
    settings = Settings(storage_root=tmp_path, _env_file=None)
    job_id = seed_parse_job(session_factory, tmp_path)
    parser = FakeParser()
    monkeypatch.setenv("LLM_ENABLE", "True")

    process_parse_job(
        job_id,
        session_factory=session_factory,
        settings=settings,
        registry=FakeRegistry(parser),
    )

    assert parser.last_options is not None
    assert parser.last_options.use_llm is True


def test_process_parse_job_marks_job_failed_with_sanitized_error(tmp_path: Path) -> None:
    session_factory = create_session_factory()
    settings = Settings(storage_root=tmp_path, _env_file=None)
    job_id = seed_parse_job(session_factory, tmp_path)

    process_parse_job(
        job_id,
        session_factory=session_factory,
        settings=settings,
        registry=FakeRegistry(FailingParser()),
    )

    with session_factory() as session:
        job = session.get(ParseJob, job_id)
        assert job is not None
        assert job.status == JobStatus.FAIL
        assert job.document_version.document.status == DocumentStatus.PARSE_FAIL
        assert job.error_message is not None
        assert str(tmp_path) not in job.error_message
        assert "<storage>" in job.error_message


def create_session_factory() -> sessionmaker[Session]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)


def seed_parse_job(session_factory: sessionmaker[Session], storage_root: Path) -> str:
    source_path = storage_root / "documents" / "manual.docx"
    source_path.parent.mkdir(parents=True, exist_ok=True)
    source_path.write_bytes(b"docx")

    with session_factory() as session:
        document = Document(title="Manual")
        version = DocumentVersion(
            version_number=1,
            original_filename="manual.docx",
            storage_key="documents/manual.docx",
            file_size_bytes=source_path.stat().st_size,
        )
        job = ParseJob(status=JobStatus.UPLOADED)
        version.parse_jobs.append(job)
        document.versions.append(version)
        session.add(document)
        session.commit()
        return job.id
