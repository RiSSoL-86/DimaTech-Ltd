from pydantic_settings import BaseSettings, SettingsConfigDict


class SecuritySettings(BaseSettings):
    """Read security secrets from SECURITY_* env vars."""

    model_config = SettingsConfigDict(
        env_file="src/.env",
        env_file_encoding="utf-8",
        env_prefix="SECURITY_",
        extra="ignore",
    )

    admin_api_key: str
    webhook_secret_key: str
