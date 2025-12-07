"""Simple API key based security dependency."""

from __future__ import annotations

from fastapi import Header, HTTPException, status

from app.core.config import settings


async def enforce_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """Validate API key if it is configured.

    If ``settings.api_key`` is not set, this dependency is effectively disabled.
    """
    if settings.api_key is None:
        return

    if x_api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key provided.",
        )
