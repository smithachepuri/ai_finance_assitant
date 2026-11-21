"""Market data service with yFinance integration and caching."""

import logging
from datetime import datetime, timedelta
from typing import Any

import yfinance as yf
from tenacity import retry, stop_after_attempt, wait_exponential

from src.core.config import MARKET_DATA_CACHE_TTL

logger = logging.getLogger(__name__)


class MarketDataService:
    """Fetches real-time market data with caching and error handling."""

    def __init__(self, cache_ttl_seconds: int = MARKET_DATA_CACHE_TTL):
        self._cache: dict[str, tuple[Any, datetime]] = {}
        self._cache_ttl = timedelta(seconds=cache_ttl_seconds)

    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached data is still valid."""
        if cache_key not in self._cache:
            return False
        _, cached_at = self._cache[cache_key]
        return datetime.now() - cached_at < self._cache_ttl

    def _get_cached(self, cache_key: str) -> Any | None:
        """Retrieve from cache if valid."""
        if self._is_cache_valid(cache_key):
            return self._cache[cache_key][0]
        return None

    def _set_cache(self, cache_key: str, data: Any) -> None:
        """Store in cache."""
        self._cache[cache_key] = (data, datetime.now())

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def get_quote(self, symbol: str) -> dict[str, Any]:
        """
        Get current quote for a symbol.
        Returns dict with price, change, volume, etc.
        """
        cache_key = f"quote:{symbol.upper()}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        try:
            ticker = yf.Ticker(symbol.upper())
            info = ticker.info
            hist = ticker.history(period="5d")

            if hist.empty:
                return {
                    "symbol": symbol.upper(),
                    "price": info.get("currentPrice") or info.get("regularMarketPrice"),
                    "change": None,
                    "change_percent": None,
                    "volume": info.get("volume"),
                    "error": "Insufficient data",
                }

            current = hist["Close"].iloc[-1]
            previous = hist["Close"].iloc[-2] if len(hist) > 1 else current
            change = current - previous
            change_pct = (change / previous * 100) if previous else 0

            result = {
                "symbol": symbol.upper(),
                "price": round(current, 2),
                "change": round(change, 2),
                "change_percent": round(change_pct, 2),
                "volume": int(hist["Volume"].iloc[-1]) if "Volume" in hist.columns else None,
                "high_52w": info.get("fiftyTwoWeekHigh"),
                "low_52w": info.get("fiftyTwoWeekLow"),
            }
            self._set_cache(cache_key, result)
            return result
        except Exception as e:
            logger.exception("Failed to fetch quote for %s: %s", symbol, e)
            return {
                "symbol": symbol.upper(),
                "error": str(e),
                "price": None,
            }

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    def get_multiple_quotes(self, symbols: list[str]) -> dict[str, dict]:
        """Get quotes for multiple symbols."""
        results = {}
        for symbol in symbols:
            results[symbol] = self.get_quote(symbol)
        return results

    def get_market_overview(self) -> dict[str, Any]:
        """Get overview of major market indices."""
        indices = ["^GSPC", "^DJI", "^IXIC", "^RUT", "SPY", "QQQ"]
        results = {}
        for symbol in indices:
            quote = self.get_quote(symbol)
            if "error" not in quote or quote.get("price"):
                results[symbol] = quote
        return results

    def get_historical_data(
        self, symbol: str, period: str = "1mo"
    ) -> dict[str, Any]:
        """Get historical price data for charting."""
        cache_key = f"hist:{symbol.upper()}:{period}"
        cached = self._get_cached(cache_key)
        if cached is not None:
            return cached

        try:
            ticker = yf.Ticker(symbol.upper())
            hist = ticker.history(period=period)

            if hist.empty or len(hist) < 2:
                return {"symbol": symbol, "data": [], "error": "Insufficient data"}

            data = [
                {
                    "date": idx.strftime("%Y-%m-%d"),
                    "open": round(row["Open"], 2),
                    "high": round(row["High"], 2),
                    "low": round(row["Low"], 2),
                    "close": round(row["Close"], 2),
                    "volume": int(row["Volume"]) if "Volume" in row else None,
                }
                for idx, row in hist.iterrows()
            ]

            result = {"symbol": symbol.upper(), "data": data}
            self._set_cache(cache_key, result)
            return result
        except Exception as e:
            logger.exception("Failed to fetch history for %s: %s", symbol, e)
            return {"symbol": symbol, "data": [], "error": str(e)}
