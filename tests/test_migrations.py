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
        "documents",
        "document_versions",
        "indexing_records",
        "parse_jobs",
        "parse_artifacts",
    }.issubset(set(inspector.get_table_names()))

    command.downgrade(config, "base")

    assert "documents" not in set(inspect(engine).get_table_names())
    engine.dispose()
