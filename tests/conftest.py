"""Pytest fixtures."""

import pytest
from unittest.mock import MagicMock

try:
    from langchain_core.embeddings import FakeEmbeddings
except ImportError:
    from langchain_community.embeddings import FakeEmbeddings
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage


@pytest.fixture
def mock_llm():
    """Mock LLM for testing."""
    llm = MagicMock(spec=BaseChatModel)
    llm.invoke.return_value = AIMessage(content="This is a test response.")
    return llm


@pytest.fixture
def fake_embeddings():
    """Fake embeddings for testing (no API calls)."""
    return FakeEmbeddings(size=384)


@pytest.fixture
def sample_portfolio():
    """Sample portfolio for testing."""
    return {
        "holdings": [
            {"symbol": "AAPL", "shares": 10, "average_cost": 150},
            {"symbol": "MSFT", "shares": 5, "average_cost": 300},
        ],
        "total_value": 5000,
    }
