import pytest

from src.data.store import init_db, get_portfolio
from src.agents.portfolio_analysis_agent import PortfolioAnalysisAgent

# Pre-seed DB with known values
def setup_module(module):
    init_db()
    # Insert some test data into the DB
    # Use sqlite directly for test simplicity
    import sqlite3
    from config.settings import DB_PATH
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM portfolio")
    cursor.execute("INSERT INTO portfolio (symbol, shares) VALUES (?, ?)", ("AAPL", 1))
    cursor.execute("INSERT INTO portfolio (symbol, shares) VALUES (?, ?)", ("MSFT", 2))
    conn.commit()
    conn.close()

def test_can_handle_portfolio_request():
    agent = PortfolioAnalysisAgent()
    assert agent.can_handle("analyze my portfolio")
    assert agent.can_handle("show portfolio performance")
    assert not agent.can_handle("tell me a joke")

def test_handle_portfolio_analysis():
    agent = PortfolioAnalysisAgent()
    response = agent.handle("analyze portfolio", {})
    # Must return a string summary
    assert isinstance(response, str)
    # Should contain AAPL or MSFT
    assert "AAPL" in response or "MSFT" in response

