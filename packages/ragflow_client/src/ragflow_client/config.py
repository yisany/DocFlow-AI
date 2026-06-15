from pydantic_settings import BaseSettings, SettingsConfigDict


class RagflowSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="RAGFLOW_", extra="ignore")

    base_url: str = ""
    api_key: str = ""

    @property
    def configured(self) -> bool:
        return bool(self.base_url and self.api_key)

