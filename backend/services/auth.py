"""Simple API-key authentication for FastAPI routes."""

from __future__ import annotations

import os
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)


def _load_api_key() -> str:
    """Read the API key from the environment variable."""
    return os.getenv("API_KEY", "")


def verify_api_key(
    api_key: Annotated[str | None, Depends(API_KEY_HEADER)],
) -> str | None:
    """Validate the API key provided in the ``X-API-Key`` header.

    If no ``API_KEY`` is configured in the environment, authentication is
    skipped (open access).  Otherwise the header must match exactly.

    Raises
    ------
    HTTPException(401)
        If the key is required and missing or invalid.
    """
    expected = _load_api_key()

    # No key configured — open access
    if not expected:
        return None

    if api_key is None or api_key != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
            headers={"WWW-Authenticate": "APIKey"},
        )

    return api_key
