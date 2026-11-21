"""Tests for data models."""

import pytest
from src.core.models import UserProfile, PortfolioHolding, Portfolio, AgentResponse


def test_user_profile_defaults():
    """UserProfile has sensible defaults."""
    p = UserProfile()
    assert p.knowledge_level == "beginner"
    assert p.risk_tolerance == "moderate"


def test_portfolio_holding():
    """PortfolioHolding validates correctly."""
    h = PortfolioHolding(symbol="AAPL", shares=10.0, average_cost=150.0)
    assert h.symbol == "AAPL"
    assert h.shares == 10.0


def test_portfolio():
    """Portfolio holds list of holdings."""
    p = Portfolio(
        holdings=[
            PortfolioHolding(symbol="AAPL", shares=5),
            PortfolioHolding(symbol="MSFT", shares=3),
        ],
        cash_balance=1000,
    )
    assert len(p.holdings) == 2
    assert p.cash_balance == 1000


def test_agent_response():
    """AgentResponse has required fields."""
    r = AgentResponse(
        content="Hello",
        agent_name="Test",
        sources=["source1"],
        citations=[],
    )
    assert r.content == "Hello"
    assert r.agent_name == "Test"
    assert r.disclaimer is True
