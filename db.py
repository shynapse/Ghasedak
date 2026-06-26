import sqlite3
import os

BASE_DIR = os.path.dirname(__file__)
DB_FILE = os.path.join(BASE_DIR, "subscribers.db")


def init_db() -> None:
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS subscribers (
        chat_id         TEXT PRIMARY KEY,
        first_name      TEXT,
        enabled         INTEGER NOT NULL DEFAULT 1,
        hour            INTEGER NOT NULL DEFAULT 7,
        waiting_for_hour INTEGER NOT NULL DEFAULT 0)""")
        # Add column if upgrading from old schema
        try:
            conn.execute("ALTER TABLE subscribers ADD COLUMN waiting_for_hour INTEGER NOT NULL DEFAULT 0")
        except Exception:
            pass
        conn.commit()


def get_subscriber(chat_id: str) -> dict | None:
    with sqlite3.connect(DB_FILE) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM subscribers WHERE chat_id = ?", (chat_id,)
        ).fetchone()
    return dict(row) if row else None


def upsert_subscriber(chat_id: str, first_name: str, enabled: bool, hour: int) -> None:
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute(
            """
            INSERT INTO subscribers
            (chat_id, first_name, enabled, hour)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(chat_id) DO UPDATE SET
                first_name = excluded.first_name,
                enabled    = excluded.enabled,
                hour       = excluded.hour
            """,
            (chat_id, first_name, int(enabled), hour)
        )
        conn.commit()


def set_enabled(chat_id: str, enabled: bool) -> None:
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute(
            "UPDATE subscribers SET enabled = ? WHERE chat_id = ?",
            (int(enabled), chat_id),
        )
        conn.commit()


def set_waiting_for_hour(chat_id: str, waiting: bool) -> None:
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute(
            "UPDATE subscribers SET waiting_for_hour = ? WHERE chat_id = ?",
            (int(waiting), chat_id),
        )
        conn.commit()


def get_all_active() -> list[dict]:
    with sqlite3.connect(DB_FILE) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM subscribers WHERE enabled = 1"
        ).fetchall()
    return [dict(r) for r in rows]