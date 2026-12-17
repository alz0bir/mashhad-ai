import os
from urllib.parse import urlsplit

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Mashhad API"
    app_env: str = "development"
    cors_origins: str = "http://localhost:3000"
    database_url: str = "sqlite:///./mashhad_dev.db"
    jwt_secret_key: str = "development-only-change-this-secret-before-production"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 30
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()


def _require_postgres_url(value: str | None, variable_name: str) -> str:
    if not value or not value.startswith(("postgres://", "postgresql://")):
        raise RuntimeError(f"{variable_name} must be a PostgreSQL connection URL in production")
    return value


def validate_production_settings() -> None:
    if settings.app_env.lower() != "production":
        return

    if settings.jwt_secret_key == "development-only-change-this-secret-before-production" or len(settings.jwt_secret_key) < 32:
        raise RuntimeError("A strong JWT_SECRET_KEY (32+ characters) is required in production")

    _require_postgres_url(settings.database_url, "DATABASE_URL")

    migration_url = _require_postgres_url(os.getenv("MIGRATION_DATABASE_URL"), "MIGRATION_DATABASE_URL")
    migration_host = urlsplit(migration_url).hostname or ""
    if "-pooler" in migration_host:
        raise RuntimeError("MIGRATION_DATABASE_URL must use Neon's direct (non-pooler) endpoint")
