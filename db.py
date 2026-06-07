from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path

try:
    from sqlite_utils import Database as SQLiteUtilsDatabase
except ImportError:  # pragma: no cover - fallback for environments without the new dependency
    SQLiteUtilsDatabase = None


APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "data" / "knowledge.db"

SUMMARY_FIELDS = {
    "core_idea": "TEXT NOT NULL DEFAULT ''",
    "key_points": "TEXT NOT NULL DEFAULT ''",
    "learning_value": "TEXT NOT NULL DEFAULT ''",
    "practice_advice": "TEXT NOT NULL DEFAULT ''",
    "next_step": "TEXT NOT NULL DEFAULT ''",
}


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_database() -> SQLiteUtilsDatabase | None:
    if SQLiteUtilsDatabase is None:
        return None
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return SQLiteUtilsDatabase(DB_PATH)


def ensure_column(conn: sqlite3.Connection, column_name: str, definition: str) -> None:
    columns = {
        row["name"]
        for row in conn.execute("PRAGMA table_info(resources)").fetchall()
    }
    if column_name not in columns:
        conn.execute(f"ALTER TABLE resources ADD COLUMN {column_name} {definition}")


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS resources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL DEFAULT '',
                url TEXT NOT NULL DEFAULT '',
                keywords TEXT NOT NULL DEFAULT '',
                content_preview TEXT NOT NULL DEFAULT '',
                note TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                core_idea TEXT NOT NULL DEFAULT '',
                key_points TEXT NOT NULL DEFAULT '',
                learning_value TEXT NOT NULL DEFAULT '',
                practice_advice TEXT NOT NULL DEFAULT '',
                next_step TEXT NOT NULL DEFAULT ''
            )
            """
        )
        ensure_column(conn, "content_preview", "TEXT NOT NULL DEFAULT ''")
        ensure_column(conn, "note", "TEXT NOT NULL DEFAULT ''")
        for column_name, definition in SUMMARY_FIELDS.items():
            ensure_column(conn, column_name, definition)
        conn.commit()


def add_resource(
    title: str,
    url: str,
    keywords: str,
    content_preview: str,
    note: str,
) -> None:
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    database = get_database()
    if database is not None:
        database["resources"].insert(
            {
                "title": title,
                "url": url,
                "keywords": keywords,
                "content_preview": content_preview,
                "note": note,
                "created_at": created_at,
            }
        )
        return

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO resources (title, url, keywords, content_preview, note, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (title, url, keywords, content_preview, note, created_at),
        )
        conn.commit()


def save_ai_summary(
    resource_id: int,
    core_idea: str,
    key_points: str,
    learning_value: str,
    practice_advice: str,
    next_step: str,
) -> None:
    database = get_database()
    if database is not None:
        database["resources"].update(
            resource_id,
            {
                "core_idea": core_idea,
                "key_points": key_points,
                "learning_value": learning_value,
                "practice_advice": practice_advice,
                "next_step": next_step,
            },
        )
        return

    with get_connection() as conn:
        conn.execute(
            """
            UPDATE resources
            SET core_idea = ?, key_points = ?, learning_value = ?, practice_advice = ?, next_step = ?
            WHERE id = ?
            """,
            (
                core_idea,
                key_points,
                learning_value,
                practice_advice,
                next_step,
                resource_id,
            ),
        )
        conn.commit()


def fetch_resources() -> list[dict]:
    query = """
        SELECT
            id,
            title,
            url,
            keywords,
            COALESCE(content_preview, '') AS content_preview,
            COALESCE(note, '') AS note,
            created_at,
            COALESCE(core_idea, '') AS core_idea,
            COALESCE(key_points, '') AS key_points,
            COALESCE(learning_value, '') AS learning_value,
            COALESCE(practice_advice, '') AS practice_advice,
            COALESCE(next_step, '') AS next_step
        FROM resources
        ORDER BY id DESC
    """

    database = get_database()
    if database is not None:
        with get_connection() as conn:
            columns = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(resources)").fetchall()
            }
        if "notes" in columns:
            query = query.replace("COALESCE(note, '') AS note", "COALESCE(note, notes, '') AS note")
        return [dict(row) for row in database.query(query)]

    with get_connection() as conn:
        columns = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(resources)").fetchall()
        }
        note_expr = "COALESCE(note, '') AS note"
        if "notes" in columns:
            note_expr = "COALESCE(note, notes, '') AS note"
        rows = conn.execute(query.replace("COALESCE(note, '') AS note", note_expr)).fetchall()
    return [dict(row) for row in rows]
