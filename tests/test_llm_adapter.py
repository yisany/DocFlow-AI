import pytest
from docflow_api.config import Settings
from docflow_api.services.answer_generation import StaticLlmClient
from docflow_api.services.llm import (
    LlmDelta,
    LlmServiceError,
    PromptMessage,
    llm_settings_from_api_settings,
)


def test_llm_settings_from_api_settings() -> None:
    settings = Settings(
        llm_enabled=True,
        llm_provider=" provider ",
        llm_base_url=" https://llm.example.test ",
        llm_model=" model-a ",
        llm_api_key=" secret ",
        llm_timeout=10.0,
        _env_file=None,
    )

    llm_settings = llm_settings_from_api_settings(settings)

    assert llm_settings.configured is True
    assert llm_settings.provider == "provider"
    assert llm_settings.base_url == "https://llm.example.test"
    assert llm_settings.model == "model-a"
    assert llm_settings.api_key == "secret"
    assert llm_settings.timeout == 10.0


def test_llm_settings_requires_enabled_and_required_fields() -> None:
    settings = Settings(
        llm_enabled=False,
        llm_model="model-a",
        llm_api_key="secret",
        _env_file=None,
    )

    assert llm_settings_from_api_settings(settings).configured is False


def test_static_llm_client_streams_deltas() -> None:
    client = StaticLlmClient(["Hello", " world"])

    result = list(client.stream([PromptMessage(role="user", content="Hi")]))

    assert result == [LlmDelta(content="Hello"), LlmDelta(content=" world")]
    assert client.requests[0][0].content == "Hi"


def test_static_llm_client_can_raise_service_error() -> None:
    client = StaticLlmClient([], error=LlmServiceError("model unavailable"))

    with pytest.raises(LlmServiceError, match="model unavailable"):
        list(client.stream([PromptMessage(role="user", content="Hi")]))
