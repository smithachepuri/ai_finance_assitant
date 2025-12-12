import os
import sqlite3
from config.settings import DB_PATH

# Ensure the directory for DB exists
def ensure_db_dir():
    db_dir = os.path.dirname(DB_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir)

def init_db():
    ensure_db_dir()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS portfolio (id INTEGER PRIMARY KEY AUTOINCREMENT, symbol TEXT, shares REAL)"
    )
    conn.commit()
    conn.close()

def get_portfolio():
    ensure_db_dir()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT symbol, shares FROM portfolio")
    rows = cursor.fetchall()
    conn.close()
    return [{"symbol": r[0], "shares": r[1]} for r in rows]
