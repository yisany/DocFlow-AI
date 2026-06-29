from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="DOCFLOW_",
        extra="ignore",
        populate_by_name=True,
    )

    env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    database_url: str = "sqlite:///storage/docflow.sqlite3"
    redis_url: str = "redis://localhost:6379/0"
    storage_root: Path = Path("storage")
    max_upload_bytes: int = 25 * 1024 * 1024
    ragflow_default_dataset_id: str = ""
    llm_enabled: bool = Field(
        default=False,
        validation_alias=AliasChoices("DOCFLOW_LLM_ENABLED", "LLM_ENABLE"),
    )
    llm_provider: str = Field(
        default="",
        validation_alias=AliasChoices("DOCFLOW_LLM_PROVIDER", "LLM_PROVIDER"),
    )
    llm_base_url: str = Field(
        default="",
        validation_alias=AliasChoices("DOCFLOW_LLM_BASE_URL", "LLM_BASE_URL"),
    )
    llm_model: str = Field(
        default="",
        validation_alias=AliasChoices("DOCFLOW_LLM_MODEL", "LLM_MODEL"),
    )
    llm_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("DOCFLOW_LLM_API_KEY", "LLM_API_KEY"),
    )
    llm_timeout: float = Field(
        default=30.0,
        validation_alias=AliasChoices("DOCFLOW_LLM_TIMEOUT", "LLM_TIMEOUT"),
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
