import pytest
from config.settings import DB_PATH

from src.data.store import init_db, get_portfolio


def test_portfolio_creation():
    init_db()
    data = get_portfolio()
    assert data == []
