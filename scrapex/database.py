"""SQLite storage helpers for SCRAPEX-LK."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterable, Iterator

import pandas as pd

DB_PATH = Path("data") / "scrapex.db"


@contextmanager
def database_connection() -> Iterator[sqlite3.Connection]:
    """Open a connection, commit successful writes, and always close it."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database() -> None:
    with database_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                price REAL,
                rating TEXT,
                stock TEXT,
                category TEXT,
                url TEXT NOT NULL UNIQUE,
                scraped_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                details TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def save_products(records: Iterable[dict]) -> int:
    rows = list(records)
    if not rows:
        return 0
    affected = 0
    with database_connection() as connection:
        for item in rows:
            cursor = connection.execute(
                """
                INSERT INTO products
                    (title, price, rating, stock, category, url, scraped_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(url) DO UPDATE SET
                    title=excluded.title,
                    price=excluded.price,
                    rating=excluded.rating,
                    stock=excluded.stock,
                    category=excluded.category,
                    scraped_at=excluded.scraped_at
                """,
                (
                    item.get("title", ""),
                    item.get("price"),
                    item.get("rating", "Unknown"),
                    item.get("stock", "Unknown"),
                    item.get("category", "Uncategorised"),
                    item.get("url", ""),
                    item.get("scraped_at", ""),
                ),
            )
            affected += max(cursor.rowcount, 0)
    return affected


def load_products() -> pd.DataFrame:
    with database_connection() as connection:
        return pd.read_sql_query(
            "SELECT title, price, rating, stock, category, url, scraped_at "
            "FROM products ORDER BY scraped_at DESC",
            connection,
        )


def add_log(action: str, details: str, status: str = "Success") -> None:
    from datetime import datetime, timezone

    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with database_connection() as connection:
        connection.execute(
            "INSERT INTO activity_logs (action, details, status, created_at) "
            "VALUES (?, ?, ?, ?)",
            (action, details, status, timestamp),
        )


def load_logs(limit: int = 100) -> pd.DataFrame:
    with database_connection() as connection:
        return pd.read_sql_query(
            "SELECT action, details, status, created_at "
            "FROM activity_logs ORDER BY id DESC LIMIT ?",
            connection,
            params=(limit,),
        )


def clear_products() -> None:
    with database_connection() as connection:
        connection.execute("DELETE FROM products")
