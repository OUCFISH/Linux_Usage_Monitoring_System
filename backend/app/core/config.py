from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Usage Monitoring System API"
    app_env: str = "development"
    api_v1_prefix: str = "/api/v1"
    host: str = "0.0.0.0"
    port: int = 8000
    postgres_dsn: str = "postgresql://postgres:postgres@127.0.0.1:5432/usage_monitoring"
    redis_dsn: str = "redis://127.0.0.1:6379/0"
    collect_interval_seconds: int = 5
    alert_evaluate_interval_seconds: int = 10

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)


@lru_cache
def get_settings() -> Settings:
    return Settings()

