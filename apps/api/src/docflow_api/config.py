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
    database_url: str = "postgresql+psycopg://docflow:docflow@localhost:5432/docflow"
    redis_url: str = "redis://localhost:6379/0"
    storage_root: Path = Path("storage")


@lru_cache
def get_settings() -> Settings:
    return Settings()

