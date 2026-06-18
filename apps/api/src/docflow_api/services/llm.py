from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol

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
