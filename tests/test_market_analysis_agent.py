import pytest
from src.agents.market_analysis_agent import MarketAnalysisAgent

def test_can_handle_market():
    agent = MarketAnalysisAgent()
    assert agent.can_handle("Show me stock price for AAPL")
    assert agent.can_handle("Market trend for TSLA")
    assert not agent.can_handle("Tell me a joke")

def test_handle_without_symbol():
    agent = MarketAnalysisAgent()
    resp = agent.handle("Give me market data", {})
    assert isinstance(resp, str)
    assert "Please specify" in resp

def test_handle_with_mock(monkeypatch):
    # Try monkeypatch yfinance
    class FakeTicker:
        def history(self, period):
            import pandas as pd
            # Create a small DataFrame with two close prices
            return pd.DataFrame({"Close":[100, 105]})

    monkeypatch.setattr("yfinance.Ticker", lambda sym: FakeTicker())

    agent = MarketAnalysisAgent()
    resp = agent.handle("Stock price for FAKE", {})
    assert "FAKE Price" in resp
    assert isinstance(resp, str)
