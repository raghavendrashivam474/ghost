"""Centralized structured logging with secret redaction for GHOST."""

import logging
import re
import sys
from typing import ClassVar


class SecretRedactionFilter(logging.Filter):
    """Filter that masks potential API keys and secrets in log messages."""

    PATTERNS: ClassVar[list[re.Pattern[str]]] = [
        re.compile(r"(api[_-]?key\s*[:=]\s*)(['\"]?[\w\-]+['\"]?)", re.IGNORECASE),
        re.compile(r"(bearer\s+)([A-Za-z0-9_\-\.]{10,})", re.IGNORECASE),
        re.compile(r"(token\s*[:=]\s*)(['\"]?[\w\-]+['\"]?)", re.IGNORECASE),
        re.compile(r"(secret\s*[:=]\s*)(['\"]?[\w\-]+['\"]?)", re.IGNORECASE),
    ]

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            for pattern in self.PATTERNS:
                record.msg = pattern.sub(r"\1[REDACTED]", record.msg)
        if record.args and isinstance(record.args, tuple):
            redacted_args = []
            for arg in record.args:
                if isinstance(arg, str):
                    for pattern in self.PATTERNS:
                        arg = pattern.sub(r"\1[REDACTED]", arg)
                redacted_args.append(arg)
            record.args = tuple(redacted_args)
        return True


def configure_logging(log_level: str = "INFO") -> None:
    """Configure standard GHOST application logging format and filters."""
    root_logger = logging.getLogger("ghost")
    root_logger.setLevel(log_level.upper())

    # Avoid duplicate handlers if reconfigured
    if not root_logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] %(name)s (%(filename)s:%(lineno)d): %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        handler.addFilter(SecretRedactionFilter())
        root_logger.addHandler(handler)
        root_logger.propagate = False


def get_logger(name: str) -> logging.Logger:
    """Return a scoped logger within the ghost namespace."""
    if not name.startswith("ghost.") and name != "ghost":
        name = f"ghost.{name}"
    return logging.getLogger(name)
