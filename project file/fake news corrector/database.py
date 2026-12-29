import sqlite3
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent / "fake_news.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_database():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                label TEXT NOT NULL,
                confidence REAL NOT NULL,
                explanation TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def save_history(text, label, confidence, explanation):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO history (text, label, confidence, explanation)
            VALUES (?, ?, ?, ?)
            """,
            (text, label, confidence, explanation),
        )
        row_id = cursor.lastrowid
        row = connection.execute(
            "SELECT id, created_at FROM history WHERE id = ?",
            (row_id,),
        ).fetchone()

    return {"id": row["id"], "created_at": row["created_at"]}


def get_history(limit=30):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, text, label, confidence, explanation, created_at
            FROM history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    return [dict(row) for row in rows]


def clear_history():
    with get_connection() as connection:
        connection.execute("DELETE FROM history")
