"""FastAPI dependencies for shared injection."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends

from services.auth import verify_api_key


def get_settings() -> dict[str, str]:
    """Return a dictionary of application settings from environment variables.

    This is a thin wrapper around ``os.getenv`` that can be replaced with a
    ``pydantic-settings`` ``BaseSettings`` subclass later.
    """
    import os

    return {
        "app_name": os.getenv("APP_NAME", "AI Sheet Platform"),
        "debug": os.getenv("DEBUG", "false"),
        "api_key": os.getenv("API_KEY", ""),
        "openai_api_key": os.getenv("OPENAI_API_KEY", ""),
        "model": os.getenv("MODEL", "gpt-4"),
        "temperature": os.getenv("TEMPERATURE", "0.7"),
        "max_tokens": os.getenv("MAX_TOKENS", "2048"),
        "sheet_id": os.getenv("SHEET_ID", ""),
        "language": os.getenv("LANGUAGE", "es"),
    }


# Convenience annotated type for route injection
SettingsDep = Annotated[dict[str, str], Depends(get_settings)]
AuthDep = Annotated[str | None, Depends(verify_api_key)]
