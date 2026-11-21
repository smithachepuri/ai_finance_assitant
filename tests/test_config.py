"""Tests for configuration."""

import pytest
from src.core.config import (
    FINANCIAL_DISCLAIMER,
    RAG_TOP_K,
    MARKET_DATA_CACHE_TTL,
)


def test_disclaimer_exists():
    """Financial disclaimer is present and mentions education."""
    assert "educational" in FINANCIAL_DISCLAIMER.lower()
    assert "advice" in FINANCIAL_DISCLAIMER.lower()


def test_rag_config():
    """RAG config has reasonable defaults."""
    assert RAG_TOP_K >= 1
    assert RAG_TOP_K <= 20


def test_cache_ttl():
    """Cache TTL is positive."""
    assert MARKET_DATA_CACHE_TTL > 0
