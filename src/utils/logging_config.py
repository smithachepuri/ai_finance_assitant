"""Logging configuration."""

import logging
import sys
from pathlib import Path

# Default format
DEFAULT_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


def setup_logging(
    level: str = "INFO",
    format_string: str = DEFAULT_FORMAT,
    stream: bool = True,
) -> None:
    """Configure root logger. Optionally load level/format from config."""
    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    if not root.handlers:
        handler = logging.StreamHandler(sys.stdout) if stream else logging.NullHandler()
        handler.setFormatter(logging.Formatter(format_string))
        root.addHandler(handler)


def get_logger(name: str) -> logging.Logger:
    """Return a logger for the given module name."""
    return logging.getLogger(name)
