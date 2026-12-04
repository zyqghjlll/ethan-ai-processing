"""Store JSON records in SQLite."""

import os
import sqlite3
from contextlib import closing
from pathlib import Path


def write_record(
    *,
    source_name: str,
    user_token: str,
    occurred_at: str,
    content_json: str,
    response_text: str | None,
) -> int:
    """Persist a prepared record and its optional reply in one transaction."""
    default_path = Path.home() / ".ethan-ai-processing" / "english-practice.sqlite3"
    db_path = Path(os.getenv("ENGLISH_PRACTICE_DB_PATH", str(default_path))).expanduser()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS records (
                    id INTEGER PRIMARY KEY,
                    source_name TEXT NOT NULL,
                    user_token TEXT NOT NULL,
                    occurred_at TEXT NOT NULL,
                    content_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE (source_name, user_token, occurred_at)
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS record_responses (
                    record_id INTEGER PRIMARY KEY REFERENCES records(id) ON DELETE CASCADE,
                    response_text TEXT NOT NULL
                )
            """)
            entry_key = (source_name, user_token, occurred_at)
            inserted = connection.execute("""
                INSERT INTO records (source_name, user_token, occurred_at, content_json)
                VALUES (?, ?, ?, ?)
                ON CONFLICT (source_name, user_token, occurred_at) DO NOTHING
            """, (*entry_key, content_json)).rowcount == 1
            entry_id, saved_content, saved_response = connection.execute("""
                SELECT records.id, records.content_json, record_responses.response_text
                FROM records LEFT JOIN record_responses ON record_responses.record_id = records.id
                WHERE records.source_name = ? AND records.user_token = ? AND records.occurred_at = ?
            """, entry_key).fetchone()
            if inserted and response_text is not None:
                connection.execute("""
                    INSERT INTO record_responses (record_id, response_text) VALUES (?, ?)
                """, (entry_id, response_text))
            if not inserted and (saved_content, saved_response) != (content_json, response_text):
                raise ValueError("This source, user, and timestamp already identify a different record")

    return entry_id
