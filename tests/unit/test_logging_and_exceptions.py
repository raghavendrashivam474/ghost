"""Unit tests for logging and exception hierarchy (G00-03)."""

import logging

import pytest

from ghost.shared.exceptions import (
    ConfigurationError,
    ExecutionError,
    GhostError,
    InfrastructureError,
    KnowledgeGraphError,
    StorageError,
)
from ghost.shared.logging import SecretRedactionFilter, configure_logging, get_logger


@pytest.mark.unit
def test_exception_hierarchy() -> None:
    """Verify GHOST exception inheritance structure."""
    assert issubclass(ConfigurationError, GhostError)
    assert issubclass(InfrastructureError, GhostError)
    assert issubclass(StorageError, InfrastructureError)
    assert issubclass(KnowledgeGraphError, InfrastructureError)
    assert issubclass(ExecutionError, InfrastructureError)

    err = StorageError("Failed write", details={"table": "sessions"})
    assert err.message == "Failed write"
    assert err.details == {"table": "sessions"}
    assert "StorageError" in repr(err)


@pytest.mark.unit
def test_logger_creation_and_naming() -> None:
    """Verify logger namespace scoping."""
    configure_logging("DEBUG")
    logger = get_logger("core.engine")
    assert logger.name == "ghost.core.engine"

    root_named_logger = get_logger("ghost.config")
    assert root_named_logger.name == "ghost.config"


@pytest.mark.unit
def test_secret_redaction_filter() -> None:
    """Verify secrets are masked in logging records."""
    log_filter = SecretRedactionFilter()
    record = logging.LogRecord(
        name="ghost.test",
        level=logging.INFO,
        pathname="test.py",
        lineno=1,
        msg="Connecting with api_key=ghp_secretTokenValue12345 and token: secret_999",
        args=(),
        exc_info=None,
    )
    log_filter.filter(record)
    assert "ghp_secretTokenValue12345" not in str(record.msg)
    assert "[REDACTED]" in str(record.msg)
