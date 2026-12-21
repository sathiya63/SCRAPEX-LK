"""SQLite storage helpers for SCRAPEX-LK."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

import pandas as pd

DB_PATH = Path("data") / "scrapex.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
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
    inserted = 0
    with get_connection() as connection:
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
            inserted += max(cursor.rowcount, 0)
    return inserted


def load_products() -> pd.DataFrame:
    with get_connection() as connection:
        return pd.read_sql_query(
            "SELECT title, price, rating, stock, category, url, scraped_at "
            "FROM products ORDER BY scraped_at DESC",
            connection,
        )


def add_log(action: str, details: str, status: str = "Success") -> None:
    from datetime import datetime, timezone

    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO activity_logs (action, details, status, created_at) "
            "VALUES (?, ?, ?, ?)",
            (action, details, status, timestamp),
        )


def load_logs(limit: int = 100) -> pd.DataFrame:
    with get_connection() as connection:
        return pd.read_sql_query(
            "SELECT action, details, status, created_at "
            "FROM activity_logs ORDER BY id DESC LIMIT ?",
            connection,
            params=(limit,),
        )


def clear_products() -> None:
    with get_connection() as connection:
        connection.execute("DELETE FROM products")
