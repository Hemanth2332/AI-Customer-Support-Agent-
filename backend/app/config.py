from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Refund Agent"
    api_prefix: str = "/api"
    gemini_api_key: str = ""
    model_name: str = "gemini-2.5-flash"
    log_level: str = "INFO"
    database_url: str = "sqlite:///./app/data/refund_agent.db"
    cors_origins: list[str] = ["http://localhost:5173", "http://frontend:5173"]
    policy_path: Path = Path("app/data/refund_policy.md")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
