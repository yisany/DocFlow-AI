from ragflow_client import RagflowSettings


def test_default_settings():
    settings = RagflowSettings()

    assert settings.base_url == ""
    assert settings.api_key == ""
    assert settings.timeout == 30.0
    assert settings.upload_timeout == 60.0
    assert not settings.configured


def test_configured_property_requires_base_url_and_api_key():
    assert not RagflowSettings(base_url="http://localhost:9380").configured
    assert not RagflowSettings(api_key="test-key").configured
    assert RagflowSettings(base_url="http://localhost:9380", api_key="test-key").configured


def test_custom_timeout_settings():
    settings = RagflowSettings(
        base_url="http://localhost:9380",
        api_key="test-key",
        timeout=12.5,
        upload_timeout=90.0,
    )

    assert settings.timeout == 12.5
    assert settings.upload_timeout == 90.0


def test_ragflow_env_prefix(monkeypatch):
    monkeypatch.setenv("RAGFLOW_BASE_URL", "http://ragflow.local:9380")
    monkeypatch.setenv("RAGFLOW_API_KEY", "env-key")
    monkeypatch.setenv("RAGFLOW_TIMEOUT", "45")
    monkeypatch.setenv("RAGFLOW_UPLOAD_TIMEOUT", "120")

    settings = RagflowSettings()

    assert settings.base_url == "http://ragflow.local:9380"
    assert settings.api_key == "env-key"
    assert settings.timeout == 45.0
    assert settings.upload_timeout == 120.0
    assert settings.configured
