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

def validate_production_settings() -> None:
    if settings.app_env.lower() == "production":
        if settings.jwt_secret_key == "development-only-change-this-secret-before-production" or len(settings.jwt_secret_key) < 32:
            raise RuntimeError("A strong JWT_SECRET_KEY (32+ characters) is required in production")
