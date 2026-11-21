"""Tests for workflow (LangGraph orchestration)."""

import pytest
from unittest.mock import MagicMock, patch

from src.workflow import FinanceAssistantGraph, create_assistant
from src.core.config import RAG_TOP_K


@pytest.fixture
def mock_kb():
    """Mock knowledge base service."""
    kb = MagicMock()
    kb.get_context_for_rag.return_value = "Relevant context about investing."
    kb.get_sources_for_citation.return_value = ["Source 1"]
    return kb


@pytest.fixture
def mock_market():
    """Mock market data service."""
    market = MagicMock()
    market.get_market_overview.return_value = {
        "^GSPC": {"symbol": "^GSPC", "price": 5000.0, "change_percent": 0.5},
    }
    market.get_multiple_quotes.return_value = {
        "AAPL": {"symbol": "AAPL", "price": 150.0, "change_percent": 1.2},
    }
    return market


@pytest.fixture
def graph(mock_llm, mock_kb, mock_market):
    """Finance assistant graph with all dependencies mocked."""
    return FinanceAssistantGraph(
        llm=mock_llm,
        knowledge_base=mock_kb,
        market_data=mock_market,
    )


def test_create_assistant_factory(mock_llm, mock_kb, mock_market):
    """create_assistant returns FinanceAssistantGraph."""
    with patch("src.workflow.graph.get_llm", return_value=mock_llm):
        assistant = create_assistant(
            llm=mock_llm,
            knowledge_base=mock_kb,
            market_data=mock_market,
        )
    assert isinstance(assistant, FinanceAssistantGraph)
    assert assistant.llm is mock_llm
    assert assistant.kb is mock_kb
    assert assistant.market_data is mock_market


def test_graph_invoke_returns_response_dict(graph):
    """invoke runs the graph and returns response dict with content and agent_name."""
    result = graph.invoke("What is compound interest?")
    assert isinstance(result, dict)
    assert "content" in result
    assert "agent_name" in result
    assert result["content"].startswith("This is a test response.")
    assert "Disclaimer" in result["content"]
    graph.kb.get_context_for_rag.assert_called_once()
    graph.kb.get_sources_for_citation.assert_called_once()


def test_graph_invoke_calls_rag_with_query(graph):
    """RAG node receives the user query."""
    graph.invoke("Explain Roth IRA")
    graph.kb.get_context_for_rag.assert_called_once_with("Explain Roth IRA", k=RAG_TOP_K)


def test_extract_symbols_dollar_ticker(graph):
    """_extract_symbols extracts $AAPL style symbols."""
    symbols = graph._extract_symbols("What is $AAPL trading at?")
    assert "AAPL" in symbols


def test_extract_symbols_stock_keyword(graph):
    """_extract_symbols extracts tickers when query mentions stock/price."""
    symbols = graph._extract_symbols("stock price for MSFT and AAPL")
    assert "MSFT" in symbols or "AAPL" in symbols


def test_get_market_context_no_symbols_uses_overview(graph):
    """When no symbols extracted, uses market overview."""
    ctx = graph._get_market_context("What is the market doing?")
    graph.market_data.get_market_overview.assert_called_once()
    assert "5000" in ctx or "0.5" in ctx


def test_get_market_context_with_symbols_uses_quotes(graph):
    """When symbols extracted, fetches multiple quotes."""
    ctx = graph._get_market_context("What is the stock price of AAPL?")
    graph.market_data.get_multiple_quotes.assert_called()
    assert "150" in ctx or "1.2" in ctx


def test_route_node(graph):
    """_route_node sets primary_agent from router."""
    state = {"query": "What is investing?"}
    out = graph._route_node(state)
    assert "routing" in out
    assert "primary_agent" in out
    assert out["primary_agent"] == "finance_qa"


def test_rag_node(graph):
    """_rag_node populates rag_context and sources."""
    state = {"query": "taxes"}
    out = graph._rag_node(state)
    assert out["rag_context"] == "Relevant context about investing."
    assert out["sources"] == ["Source 1"]


def test_rag_node_on_exception(graph):
    """_rag_node handles KB exception."""
    graph.kb.get_context_for_rag.side_effect = Exception("DB error")
    state = {"query": "taxes"}
    out = graph._rag_node(state)
    assert "No relevant articles" in out["rag_context"]
    assert out["sources"] == []


def test_market_node_market_agent_fetches_context(graph):
    """_market_node fetches market context when primary_agent is market_analysis."""
    state = {"query": "stocks", "primary_agent": "market_analysis"}
    out = graph._market_node(state)
    assert out["market_context"]
    graph.market_data.get_market_overview.assert_called()


def test_market_node_finance_qa_no_market_keyword(graph):
    """_market_node leaves market_context empty when not market query."""
    state = {"query": "What is diversification?", "primary_agent": "finance_qa"}
    out = graph._market_node(state)
    assert out["market_context"] == ""


def test_market_node_price_keyword_fetches(graph):
    """_market_node fetches when query contains 'price'."""
    state = {"query": "What is the price of AAPL?", "primary_agent": "finance_qa"}
    out = graph._market_node(state)
    assert "market_context" in out
