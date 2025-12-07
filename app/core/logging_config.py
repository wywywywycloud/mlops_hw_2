"""Logging configuration for the service."""

from __future__ import annotations

import logging
import sys


def configure_logging() -> None:
    """Configure root logger for the application."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
        stream=sys.stdout,
    )
