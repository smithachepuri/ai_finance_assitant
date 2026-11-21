"""Tests for query router."""

import pytest
from unittest.mock import MagicMock
from langchain_core.messages import AIMessage

from src.agents.router import route_query, AGENTS


@pytest.fixture
def mock_llm():
    llm = MagicMock()
    return llm


def test_route_finance_query(mock_llm):
    """Finance education queries route to finance_qa."""
    mock_llm.invoke.return_value = AIMessage(
        content='{"primary_agent": "finance_qa", "confidence": 0.9}'
    )
    result = route_query(mock_llm, "What is compound interest?")
    assert result["primary_agent"] == "finance_qa"
    assert result["confidence"] == 0.9


def test_route_tax_query(mock_llm):
    """Tax queries route to tax_education."""
    mock_llm.invoke.return_value = AIMessage(
        content='{"primary_agent": "tax_education", "confidence": 0.95}'
    )
    result = route_query(mock_llm, "Explain Roth IRA vs Traditional IRA")
    assert result["primary_agent"] == "tax_education"


def test_route_market_query(mock_llm):
    """Market queries route to market_analysis."""
    mock_llm.invoke.return_value = AIMessage(
        content='{"primary_agent": "market_analysis", "confidence": 0.85}'
    )
    result = route_query(mock_llm, "What is AAPL trading at?")
    assert result["primary_agent"] == "market_analysis"


def test_route_invalid_agent_falls_back(mock_llm):
    """Invalid agent name falls back to finance_qa."""
    mock_llm.invoke.return_value = AIMessage(
        content='{"primary_agent": "invalid_agent", "confidence": 0.5}'
    )
    result = route_query(mock_llm, "Something")
    assert result["primary_agent"] == "finance_qa"


def test_route_json_with_markdown(mock_llm):
    """Router handles JSON in markdown code block."""
    mock_llm.invoke.return_value = AIMessage(
        content='```json\n{"primary_agent": "goal_planning", "confidence": 0.8}\n```'
    )
    result = route_query(mock_llm, "How do I save for retirement?")
    assert result["primary_agent"] == "goal_planning"
