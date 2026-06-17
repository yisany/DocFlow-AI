from docflow_api.config import Settings


def test_ragflow_default_dataset_id_defaults_to_empty() -> None:
    settings = Settings(_env_file=None)

    assert settings.ragflow_default_dataset_id == ""


def test_ragflow_default_dataset_id_reads_docflow_env(monkeypatch) -> None:
    monkeypatch.setenv("DOCFLOW_RAGFLOW_DEFAULT_DATASET_ID", "dataset-123")

    settings = Settings(_env_file=None)

    assert settings.ragflow_default_dataset_id == "dataset-123"
