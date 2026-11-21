"""Tests for utils (errors, logging)."""

import logging
import pytest

from src.utils.errors import (
    FinanceAssistantError,
    ConfigurationError,
    LLMError,
    RAGError,
    MarketDataError,
)
from src.utils.logging_config import (
    get_logger,
    setup_logging,
    DEFAULT_FORMAT,
)


# --- Errors ---


def test_finance_assistant_error_message():
    """FinanceAssistantError stores message and details."""
    err = FinanceAssistantError("Something failed", details="extra")
    assert err.message == "Something failed"
    assert err.details == "extra"
    assert str(err) == "Something failed"


def test_finance_assistant_error_no_details():
    """FinanceAssistantError works without details."""
    err = FinanceAssistantError("Oops")
    assert err.details is None


def test_configuration_error_subclass():
    """ConfigurationError is a FinanceAssistantError."""
    err = ConfigurationError("Bad config")
    assert isinstance(err, FinanceAssistantError)
    assert err.message == "Bad config"


def test_llm_error_subclass():
    """LLMError is a FinanceAssistantError."""
    err = LLMError("API failed")
    assert isinstance(err, FinanceAssistantError)


def test_rag_error_subclass():
    """RAGError is a FinanceAssistantError."""
    err = RAGError("Search failed")
    assert isinstance(err, FinanceAssistantError)


def test_market_data_error_subclass():
    """MarketDataError is a FinanceAssistantError."""
    err = MarketDataError("Quote failed")
    assert isinstance(err, FinanceAssistantError)


# --- Logging ---


def test_get_logger_returns_logger():
    """get_logger returns a standard Logger."""
    logger = get_logger("test.module")
    assert isinstance(logger, logging.Logger)
    assert logger.name == "test.module"


def test_get_logger_same_name_same_instance():
    """Same name returns same logger instance."""
    a = get_logger("same")
    b = get_logger("same")
    assert a is b


def test_setup_logging_sets_level():
    """setup_logging sets root logger level."""
    setup_logging(level="DEBUG", stream=False)
    root = logging.getLogger()
    assert root.level == logging.DEBUG


def test_default_format_constant():
    """DEFAULT_FORMAT contains expected placeholders."""
    assert "%(name)s" in DEFAULT_FORMAT
    assert "%(levelname)s" in DEFAULT_FORMAT
