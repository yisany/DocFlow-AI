from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any, Protocol

from openai import OpenAI, OpenAIError

from docflow_api.config import Settings


class LlmServiceError(RuntimeError):
    pass


@dataclass(frozen=True)
class LlmSettings:
    enabled: bool
    provider: str
    base_url: str
    model: str
    api_key: str
    timeout: float

    @property
    def configured(self) -> bool:
        return bool(self.enabled and self.base_url and self.model and self.api_key)


@dataclass(frozen=True)
class PromptMessage:
    role: str
    content: str


@dataclass(frozen=True)
class LlmDelta:
    content: str


class LlmClient(Protocol):
    def stream(self, messages: list[PromptMessage]) -> Iterable[LlmDelta]:
        ...


def llm_settings_from_api_settings(settings: Settings) -> LlmSettings:
    return LlmSettings(
        enabled=settings.llm_enabled,
        provider=settings.llm_provider.strip(),
        base_url=settings.llm_base_url.strip(),
        model=settings.llm_model.strip(),
        api_key=settings.llm_api_key.strip(),
        timeout=settings.llm_timeout,
    )


class OpenAICompatibleLlmClient:
    def __init__(self, settings: LlmSettings) -> None:
        if not settings.configured:
            raise LlmServiceError("LLM is not configured")

        self.settings = settings
        self.client = OpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
            timeout=settings.timeout,
        )

    def stream(self, messages: list[PromptMessage]) -> Iterable[LlmDelta]:
        try:
            stream = self.client.chat.completions.create(
                model=self.settings.model,
                messages=[serialize_prompt_message(message) for message in messages],
                stream=True,
            )
            for chunk in stream:
                content = chunk_delta_content(chunk)
                if content:
                    yield LlmDelta(content=content)
        except OpenAIError as exc:
            raise LlmServiceError(str(exc)) from exc
        except Exception as exc:  # pragma: no cover - defensive boundary
            raise LlmServiceError(f"LLM request failed: {exc}") from exc


def serialize_prompt_message(message: PromptMessage) -> dict[str, str]:
    return {"role": message.role, "content": message.content}


def chunk_delta_content(chunk: Any) -> str:
    choices = getattr(chunk, "choices", None)
    if not choices:
        return ""

    delta = getattr(choices[0], "delta", None)
    if delta is None:
        return ""

    content = getattr(delta, "content", None)
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            item.get("text", "")
            for item in content
            if isinstance(item, dict) and isinstance(item.get("text"), str)
        )
    return ""
