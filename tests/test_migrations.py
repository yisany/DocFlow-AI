from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect


def test_initial_migration_upgrades_empty_sqlite_database(tmp_path) -> None:
    db_path = tmp_path / "migration.sqlite3"
    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", f"sqlite:///{db_path}")

    command.upgrade(config, "head")

    engine = create_engine(f"sqlite:///{db_path}")
    inspector = inspect(engine)

    assert {
        "conversations",
        "documents",
        "document_versions",
        "indexing_records",
        "messages",
        "message_citations",
        "parse_jobs",
        "parse_artifacts",
    }.issubset(set(inspector.get_table_names()))
    assert {"ragflow_dataset_id", "title"}.issubset(
        {column["name"] for column in inspector.get_columns("conversations")}
    )
    assert {"conversation_id", "role", "content", "status", "error_message"}.issubset(
        {column["name"] for column in inspector.get_columns("messages")}
    )
    assert {"message_id", "document_id", "document_version_id", "rank", "source_snapshot"}.issubset(
        {column["name"] for column in inspector.get_columns("message_citations")}
    )
    assert {
        "routing_overrides",
        "routing_snapshot",
        "quality_report",
        "pipeline_error",
    }.issubset(
        {column["name"] for column in inspector.get_columns("parse_jobs")}
    )

    command.downgrade(config, "base")

    assert "documents" not in set(inspect(engine).get_table_names())
    engine.dispose()
