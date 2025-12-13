import os, sqlite3
from src.config.settings import DB_PATH

def init_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS portfolio (
            symbol TEXT PRIMARY KEY,
            shares REAL
        )
    """)
    conn.commit()
    conn.close()

def get_portfolio():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT symbol, shares FROM portfolio;")
    rows = cursor.fetchall()
    conn.close()
    return [{"symbol": s, "shares": sh} for s, sh in rows]

def add_portfolio_entry(symbol: str, shares: float):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("INSERT OR REPLACE INTO portfolio (symbol, shares) VALUES (?, ?);", (symbol, shares))
    conn.commit()
    conn.close()
