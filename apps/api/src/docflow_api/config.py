from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="DOCFLOW_",
        extra="ignore",
    )

    env: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    database_url: str = "sqlite:///storage/docflow.sqlite3"
    redis_url: str = "redis://localhost:6379/0"
    storage_root: Path = Path("storage")
    max_upload_bytes: int = 25 * 1024 * 1024
    ragflow_default_dataset_id: str = ""
    llm_enabled: bool = False
    llm_provider: str = ""
    llm_base_url: str = ""
    llm_model: str = ""
    llm_api_key: str = ""
    llm_timeout: float = 30.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
