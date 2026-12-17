import sqlite3
from pathlib import Path
import pytest


DB_PATH = Path(__file__).resolve().parent / "flower_shop.db"


@pytest.fixture
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    yield conn
    conn.rollback()
    conn.close()


@pytest.fixture
def cursor(db):
    cur = db.cursor()
    yield cur
    cur.close()