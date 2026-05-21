from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Recall"
    debug: bool = True
    secret_key: str = "dev-secret-change-in-production"
    encryption_key: str = "dev-encryption-key-change-me!!"
    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"

    database_url: str = (
        "postgresql+asyncpg://wia:wia_dev_password@localhost:5433/workplace_intelligence"
    )

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    slack_client_id: str = ""
    slack_client_secret: str = ""
    slack_signing_secret: str = ""
    slack_redirect_uri: str = "http://localhost:8000/api/oauth/slack/callback"
    slack_scopes: str = (
        "channels:history,channels:read,groups:history,groups:read,im:history,users:read"
    )

    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/oauth/google/callback"


@lru_cache
def get_settings() -> Settings:
    return Settings()
