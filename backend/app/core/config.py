from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    app_name: str = "Scholarship Intelligence Platform API"
    app_env: str = "development"
    api_v1_prefix: str = "/api/v1"
    secret_key: str = "development-only-change-this-secret-key-before-deploying"
    access_token_minutes: int = 60
    refresh_token_days: int = 7
    database_url: str = "sqlite:///./scholarship_intelligence.db"
    cors_origins: str = "http://localhost:3000"
    auto_create_tables: bool = True
    require_email_verification: bool = True
    expose_dev_tokens: bool = True
    frontend_url: str = "http://localhost:3000"
    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_username: str | None = None
    smtp_password: str | None = None
    smtp_from_email: str | None = None
    smtp_starttls: bool = True
    ai_api_key: str | None = None
    ai_base_url: str = "https://api.openai.com/v1"
    ai_model: str = "gpt-4o-mini"
    ai_timeout_seconds: int = 45
    redis_url: str = "redis://redis:6379/0"
    rate_limit: str = "10/minute"
    log_level: str = "INFO"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env.strip().lower() == "production"

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()