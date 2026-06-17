from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from app_settings.app import AppSettings
from app_settings.database import DatabaseSettings
from app_settings.jwt import JWTSettings
from app_settings.security import SecuritySettings

__all__ = ["settings"]


class Settings(BaseSettings):
    """Application settings grouped by domain."""

    model_config = SettingsConfigDict(
        env_file="src/.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app: AppSettings = Field(default_factory=AppSettings)
    db: DatabaseSettings = Field(default_factory=DatabaseSettings)
    jwt: JWTSettings = Field(default_factory=JWTSettings)
    security: SecuritySettings = Field(default_factory=SecuritySettings)

    @property
    def project_name(self) -> str:
        """Application name used by FastAPI."""
        return self.app.project_name

    @property
    def debug(self) -> bool:
        """Whether debug mode is enabled."""
        return self.app.debug


@lru_cache
def get_settings() -> Settings:
    """Return the cached settings singleton."""
    return Settings()


settings = get_settings()
