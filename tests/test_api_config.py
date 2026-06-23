from docflow_api.config import Settings


def test_ragflow_default_dataset_id_defaults_to_empty() -> None:
    settings = Settings(_env_file=None)

    assert settings.ragflow_default_dataset_id == ""


def test_ragflow_default_dataset_id_reads_docflow_env(monkeypatch) -> None:
    monkeypatch.setenv("DOCFLOW_RAGFLOW_DEFAULT_DATASET_ID", "dataset-123")

    settings = Settings(_env_file=None)

    assert settings.ragflow_default_dataset_id == "dataset-123"


def test_llm_settings_default_to_disabled_and_empty() -> None:
    settings = Settings(_env_file=None)

    assert settings.llm_enabled is False
    assert settings.llm_provider == ""
    assert settings.llm_base_url == ""
    assert settings.llm_model == ""
    assert settings.llm_api_key == ""
    assert settings.llm_timeout == 30.0


def test_llm_settings_read_docflow_env(monkeypatch) -> None:
    monkeypatch.setenv("DOCFLOW_LLM_ENABLED", "true")
    monkeypatch.setenv("DOCFLOW_LLM_PROVIDER", "openai-compatible")
    monkeypatch.setenv("DOCFLOW_LLM_BASE_URL", "https://llm.example.test")
    monkeypatch.setenv("DOCFLOW_LLM_MODEL", "model-a")
    monkeypatch.setenv("DOCFLOW_LLM_API_KEY", "secret-key")
    monkeypatch.setenv("DOCFLOW_LLM_TIMEOUT", "12.5")

    settings = Settings(_env_file=None)

    assert settings.llm_enabled is True
    assert settings.llm_provider == "openai-compatible"
    assert settings.llm_base_url == "https://llm.example.test"
    assert settings.llm_model == "model-a"
    assert settings.llm_api_key == "secret-key"
    assert settings.llm_timeout == 12.5


def test_llm_settings_read_legacy_env(monkeypatch) -> None:
    monkeypatch.setenv("LLM_ENABLE", "true")
    monkeypatch.setenv("LLM_PROVIDER", "deepseek")
    monkeypatch.setenv("LLM_BASE_URL", "https://llm.example.test")
    monkeypatch.setenv("LLM_MODEL", "model-a")
    monkeypatch.setenv("LLM_API_KEY", "secret-key")
    monkeypatch.setenv("LLM_TIMEOUT", "12.5")

    settings = Settings(_env_file=None)

    assert settings.llm_enabled is True
    assert settings.llm_provider == "deepseek"
    assert settings.llm_base_url == "https://llm.example.test"
    assert settings.llm_model == "model-a"
    assert settings.llm_api_key == "secret-key"
    assert settings.llm_timeout == 12.5
