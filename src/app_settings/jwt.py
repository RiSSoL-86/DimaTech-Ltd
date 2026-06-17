from pydantic_settings import BaseSettings, SettingsConfigDict


class JWTSettings(BaseSettings):
    """Read token settings from JWT_* env vars."""

    model_config = SettingsConfigDict(
        env_file="src/.env",
        env_file_encoding="utf-8",
        env_prefix="JWT_",
        extra="ignore",
    )

    secret_key: str
    algorithm: str
    access_token_expire_minutes: int
    refresh_token_expire_days: int
