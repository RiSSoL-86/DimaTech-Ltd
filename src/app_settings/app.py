from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """General service settings."""

    model_config = SettingsConfigDict(
        env_file="src/.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    project_name: str
    debug: bool
