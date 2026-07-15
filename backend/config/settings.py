"""Centralised configuration via Pydantic Settings.

Reads values from environment variables and a ``.env`` file.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # App
    app_name: str = "AI Sheet Platform"
    app_version: str = "0.1.0"
    debug: bool = True

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_key: str = ""

    # Provider (default)
    provider: str = "gemini"
    gemini_api_key: str = ""
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    deepseek_api_key: str = ""

    # Google Sheets
    google_sheets_credentials_path: str = ""
    google_sheet_id: str = ""

    # CORS
    cors_origins: str = "http://localhost:3000"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    """Singleton factory for Settings.

    Returns a cached ``Settings`` instance so that the ``.env`` file is read
    only once per process lifetime.
    """
    return Settings()
