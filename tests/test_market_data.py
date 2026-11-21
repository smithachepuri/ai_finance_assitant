"""Tests for market data service."""

import pytest
from unittest.mock import patch, MagicMock
import pandas as pd

from src.data.market_data import MarketDataService


@pytest.fixture
def market_service():
    """Market data service with short cache TTL for tests."""
    return MarketDataService(cache_ttl_seconds=0)


def test_get_quote_returns_dict(market_service):
    """get_quote returns a dictionary with expected keys."""
    with patch("yfinance.Ticker") as mock_ticker:
        mock_hist = pd.DataFrame({
            "Close": [100, 102],
            "Volume": [1000000, 1200000],
        }, index=pd.DatetimeIndex(["2024-01-01", "2024-01-02"]))
        mock_ticker.return_value.history.return_value = mock_hist
        mock_ticker.return_value.info = {}

        result = market_service.get_quote("AAPL")
        assert isinstance(result, dict)
        assert "symbol" in result
        assert result["symbol"] == "AAPL"


def test_get_multiple_quotes(market_service):
    """get_multiple_quotes returns dict of quotes."""
    with patch.object(market_service, "get_quote", return_value={"symbol": "AAPL", "price": 150}):
        results = market_service.get_multiple_quotes(["AAPL", "MSFT"])
        assert len(results) == 2
        assert "AAPL" in results
        assert "MSFT" in results


def test_cache_stores_result(market_service):
    """Results are cached (when TTL > 0)."""
    svc = MarketDataService(cache_ttl_seconds=60)
    with patch("yfinance.Ticker") as mock_ticker:
        mock_hist = pd.DataFrame({
            "Close": [100],
            "Volume": [1000000],
        }, index=pd.DatetimeIndex(["2024-01-01"]))
        mock_ticker.return_value.history.return_value = mock_hist
        mock_ticker.return_value.info = {}

        r1 = svc.get_quote("TEST")
        r2 = svc.get_quote("TEST")
        assert r1 == r2
        assert mock_ticker.call_count == 1  # Cached, so only one fetch
