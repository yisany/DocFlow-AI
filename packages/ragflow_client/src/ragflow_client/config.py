from pydantic_settings import BaseSettings, SettingsConfigDict


class RagflowSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="RAGFLOW_", extra="ignore")

    base_url: str = ""
    api_key: str = ""
    timeout: float = 30.0
    upload_timeout: float = 60.0

    @property
    def configured(self) -> bool:
        return bool(self.base_url and self.api_key)
