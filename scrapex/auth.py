"""Basic account authentication and private dataset storage for SCRAPEX-LK.

Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes, never as plaintext.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import sqlite3
from datetime import datetime, timezone

from scrapex.database import database_connection

ITERATIONS = 310_000


def initialize_auth_tables() -> None:
    with database_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS private_datasets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL,
                row_count INTEGER NOT NULL,
                data_json TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_private_datasets_user ON private_datasets(user_id)")


def _password_hash(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, ITERATIONS
    ).hex()


def create_account(username: str, password: str) -> tuple[bool, str]:
    username = username.strip()
    if len(username) < 3 or len(username) > 32:
        return False, "Username must be between 3 and 32 characters."
    if not all(ch.isalnum() or ch in "._-" for ch in username):
        return False, "Use only letters, numbers, dots, underscores or hyphens in the username."
    if len(password) < 8:
        return False, "Use an access code with at least 8 characters."
    salt = secrets.token_bytes(16)
    hashed = _password_hash(password, salt)
    try:
        with database_connection() as conn:
            conn.execute(
                "INSERT INTO users(username,password_hash,password_salt,created_at) VALUES(?,?,?,?)",
                (username, hashed, salt.hex(), datetime.now(timezone.utc).isoformat()),
            )
        return True, "Account created. You can now sign in."
    except sqlite3.IntegrityError:
        return False, "That username is already registered."


def authenticate(username: str, password: str):
    with database_connection() as conn:
        row = conn.execute(
            "SELECT id, username, password_hash, password_salt FROM users WHERE username=? COLLATE NOCASE",
            (username.strip(),),
        ).fetchone()
    if row is None:
        # Perform a dummy derivation to reduce username-enumeration timing differences.
        _password_hash(password, b"scrapex-dummy-salt")
        return None
    candidate = _password_hash(password, bytes.fromhex(row["password_salt"]))
    if not hmac.compare_digest(candidate, row["password_hash"]):
        return None
    return {"id": int(row["id"]), "username": row["username"]}


def save_private_dataset(user_id: int, title: str, data_json: str, row_count: int) -> None:
    with database_connection() as conn:
        conn.execute(
            "INSERT INTO private_datasets(user_id,title,created_at,row_count,data_json) VALUES(?,?,?,?,?)",
            (user_id, title, datetime.now(timezone.utc).isoformat(), row_count, data_json),
        )


def list_private_datasets(user_id: int):
    with database_connection() as conn:
        return conn.execute(
            "SELECT id,title,created_at,row_count FROM private_datasets WHERE user_id=? ORDER BY id DESC",
            (user_id,),
        ).fetchall()


def get_private_dataset(user_id: int, dataset_id: int):
    with database_connection() as conn:
        return conn.execute(
            "SELECT id,title,created_at,row_count,data_json FROM private_datasets WHERE id=? AND user_id=?",
            (dataset_id, user_id),
        ).fetchone()


def delete_private_dataset(user_id: int, dataset_id: int) -> bool:
    with database_connection() as conn:
        cur = conn.execute(
            "DELETE FROM private_datasets WHERE id=? AND user_id=?",
            (dataset_id, user_id),
        )
        return cur.rowcount > 0
