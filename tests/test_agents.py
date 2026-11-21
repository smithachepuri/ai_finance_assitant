"""Tests for specialized agents."""

import pytest
from src.agents import (
    FinanceQAAgent,
    PortfolioAnalysisAgent,
    MarketAnalysisAgent,
    GoalPlanningAgent,
    NewsSynthesizerAgent,
    TaxEducationAgent,
)
from src.core.config import FINANCIAL_DISCLAIMER


@pytest.mark.parametrize(
    "agent_class",
    [
        FinanceQAAgent,
        PortfolioAnalysisAgent,
        MarketAnalysisAgent,
        GoalPlanningAgent,
        NewsSynthesizerAgent,
        TaxEducationAgent,
    ],
)
def test_agents_have_system_prompt(agent_class, mock_llm):
    """Each agent must have a non-empty system prompt."""
    agent = agent_class(mock_llm, "Test")
    prompt = agent.get_system_prompt()
    assert isinstance(prompt, str)
    assert len(prompt) > 50


def test_finance_qa_responds(mock_llm):
    """Finance Q&A agent produces valid response structure."""
    agent = FinanceQAAgent(mock_llm, "Finance Q&A")
    result = agent.respond("What is a stock?")
    assert "content" in result
    assert "agent_name" in result
    assert result["agent_name"] == "Finance Q&A"
    assert FINANCIAL_DISCLAIMER in result["content"]
    assert result["success"] is True


def test_portfolio_agent_responds(mock_llm):
    """Portfolio agent produces valid response."""
    agent = PortfolioAnalysisAgent(mock_llm, "Portfolio Analysis")
    result = agent.respond("How do I diversify?")
    assert result["content"]
    assert result["agent_name"] == "Portfolio Analysis"


def test_tax_agent_responds(mock_llm):
    """Tax agent produces valid response."""
    agent = TaxEducationAgent(mock_llm, "Tax Education")
    result = agent.respond("What is a Roth IRA?")
    assert result["content"]
    assert "Tax" in result["agent_name"] or "tax" in result["content"].lower()
