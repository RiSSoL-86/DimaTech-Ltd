from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """Read database connection values from POSTGRES_* env vars."""

    model_config = SettingsConfigDict(
        env_file="src/.env",
        env_file_encoding="utf-8",
        env_prefix="POSTGRES_",
        extra="ignore",
    )

    db: str
    user: str
    password: str
    host: str
    port: int

    @computed_field  # type: ignore[prop-decorator]
    @property
    def url(self) -> str:
        """Async DSN for SQLAlchemy + asyncpg."""
        return (
            f"postgresql+asyncpg://{self.user}:{self.password}"
            f"@{self.host}:{self.port}/{self.db}"
        )
