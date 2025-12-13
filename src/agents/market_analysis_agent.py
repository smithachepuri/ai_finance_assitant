import os
import requests
from typing import Optional

import re


import yfinance as yf
from config.settings import ALPHAVANTAGE_API_KEY

from .base_agent import BaseAgent

class MarketAnalysisAgent(BaseAgent):
    """
    Market Analysis Agent:
    Provides market insights and real-time price data.
    """

    def can_handle(self, user_input: str) -> bool:
        text = user_input.lower()
        return any(keyword in text for keyword in [
            "market", "stock", "price", "quote", "trend", "latest price"
        ])

    def handle(self, user_input: str, context: Optional[dict] = None) -> str:

        """
        Provide the latest market data for the given ticker(s).
        """ 

            # Normalize text
        text_upper = user_input.upper().strip()

        # Only proceed if the query explicitly requests a ticker
        # Look for patterns like: "PRICE FOR AAPL", "QUOTE TSLA", "STOCK GOOG"
        if not re.search(r"\b(?:PRICE|QUOTE|STOCK|TICKER)\b", text_upper):
            return "Please specify one or more ticker symbols to analyze."

        # We know the user typed something like "price" or "quote",
        # so now extract tokens that LOOK like tickers
        tokens = text_upper.split()

        # Accept only uppercase tokens of length 1–4
        tickers = [
            t
            for t in tokens
            if t.isalpha() and len(t) <= 4 and t.isupper()
            # filter out words that are clearly not tickers
            and t not in {"PRICE", "QUOTE", "STOCK", "FOR", "TICKER", "AND", "THE"}
        ]
        
        if not tickers:
            return "Please specify one or more ticker symbols to analyze."
        
        insights = []
        av_key = ALPHAVANTAGE_API_KEY




        for sym in tickers:
            data = {}

            # Try Alpha Vantage real-time quote if available
            if av_key:
                try:
                    url = (
                        "https://www.alphavantage.co/query"
                        f"?function=GLOBAL_QUOTE&symbol={sym}&apikey={av_key}"
                    )
                    r = requests.get(url, timeout=10)
                    r.raise_for_status()
                    quote = r.json().get("Global Quote")
                    if quote:
                        data["price"] = float(quote.get("05. price", 0))
                        data["change"] = float(quote.get("09. change", 0))
                        data["percent_change"] = quote.get("10. change percent", "")
                except Exception:
                    data = {}

            # Fallback to yfinance
            if not data:
                ticker_obj = yf.Ticker(sym)
                info = ticker_obj.history(period="1d")
                if not info.empty:
                    last = info["Close"].iloc[-1]
                    prev_close = info["Close"].iloc[-2] if len(info["Close"]) > 1 else last
                    data["price"] = float(last)
                    data["change"] = float(last - prev_close)
                    data["percent_change"] = f"{((last - prev_close) / prev_close * 100):.2f}%"

            # Format insight
            if data:
                insights.append(
                    f"{sym} Price: ${data.get('price', 0):,.2f}, "
                    f"Change: {data.get('change', 0):,.2f} "
                    f"({data.get('percent_change', '')})"
                )
            else:
                insights.append(f"Could not retrieve data for {sym}.")

        return "\n".join(insights)
