from typing import Optional
import yfinance as yf

from .base_agent import BaseAgent
from src.data.store import get_portfolio

class PortfolioAnalysisAgent(BaseAgent):
    """
    Portfolio Analysis Agent:
    Reviews user portfolio and provides analytics.
    """

    def can_handle(self, user_input: str) -> bool:
        """
        This agent activates when the user input relates to portfolios.
        """
        triggers = ["portfolio", "analyze portfolio", "my portfolio", "show portfolio"]
        return any(trigger in user_input.lower() for trigger in triggers)

    def handle(self, user_input: str, context: Optional[dict] = None) -> str:
        """
        Retrieves portfolio and analyzes it.
        """

        portfolio = get_portfolio()
        if not portfolio:
            return "Your portfolio is empty."

        # Fetch current market data
        symbols = [p["symbol"] for p in portfolio]
        data = yf.download(symbols, period="1d", progress=False)

        # Choose close prices
        if len(symbols) == 1:
            # Single ticker: yfinance returns a slightly different DataFrame
            close_prices = {symbols[0]: data["Close"][-1]}
        else:
            close_prices = {sym: float(data["Close"][sym].iloc[-1]) for sym in symbols}

        # Compute values
        total_value = 0
        details = []
        for p in portfolio:
            sym = p["symbol"]
            shares = p["shares"]
            price = close_prices.get(sym, 0)
            value = shares * price
            total_value += value
            details.append((sym, shares, price, value))

        # Compute allocation
        result_lines = ["**Portfolio Analysis:**"]
        for sym, shares, price, value in details:
            pct = (value / total_value * 100) if total_value > 0 else 0
            result_lines.append(
                f"{sym}: {shares} shares × ${price:,.2f} ≈ ${value:,.2f} ({pct:.1f}%)"
            )

        result_lines.append(f"Total Portfolio Value: ${total_value:,.2f}")

        # Diversification insight
        unique_symbols = len([p["symbol"] for p in portfolio])
        if unique_symbols <= 1:
            result_lines.append("Your portfolio is concentrated in a single holding.")
        else:
            result_lines.append("Your portfolio has multiple holdings. Consider diversification metrics.")

        return "\n".join(result_lines)
