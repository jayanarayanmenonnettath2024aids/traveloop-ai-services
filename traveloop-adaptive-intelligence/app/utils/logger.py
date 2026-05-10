"""
Traveloop Adaptive Intelligence Engine
utils/logger.py

Centralized structured logging.
Supports JSON or plain text format based on settings.
All modules should import this logger.
"""

import logging
import sys
import time
from pythonjsonlogger import jsonlogger
from app.config.settings import settings


def _build_logger(name: str) -> logging.Logger:
    """Build and return a configured logger instance."""
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger  # Already configured — avoid duplicate handlers

    level = getattr(logging, settings.log_level.upper(), logging.INFO)
    logger.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)

    if settings.log_format.lower() == "json":
        formatter = jsonlogger.JsonFormatter(
            fmt="%(asctime)s %(name)s %(levelname)s %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%SZ",
        )
    else:
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False
    return logger


# ── Module-level logger factory ───────────────────────────────
def get_logger(name: str) -> logging.Logger:
    """
    Usage:
        from app.utils.logger import get_logger
        logger = get_logger(__name__)
    """
    return _build_logger(name)


# ── Request timing helper ─────────────────────────────────────
class Timer:
    """Context manager for measuring and logging execution time."""

    def __init__(self, label: str, logger: logging.Logger):
        self.label = label
        self.logger = logger
        self._start: float = 0.0

    def __enter__(self):
        self._start = time.perf_counter()
        return self

    def __exit__(self, *args):
        elapsed_ms = (time.perf_counter() - self._start) * 1000
        self.logger.info(f"{self.label} completed", extra={"elapsed_ms": round(elapsed_ms, 2)})
