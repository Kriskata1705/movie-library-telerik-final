import sqlite3
from app.database import insert_query, read_query


def create(username: str, password_hash: str, role: str = "USER") -> int:
    return insert_query(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),
    )


def get_by_id(user_id: int) -> sqlite3.Row | None:
    rows = read_query("SELECT * FROM users WHERE id = ?", (user_id,))
    return rows[0] if rows else None


def get_by_username(username: str) -> sqlite3.Row | None:
    rows = read_query("SELECT * FROM users WHERE username = ?", (username,))
    return rows[0] if rows else None