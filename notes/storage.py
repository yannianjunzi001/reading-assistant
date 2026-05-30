import os
import sqlite3
from datetime import datetime, timedelta
from typing import Optional
from notes.models import ReadingNote, Summary


class NoteStorage:
    def __init__(self, db_path: str):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS reading_notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    book_name TEXT DEFAULT '',
                    note_type TEXT DEFAULT '摘抄',
                    tags TEXT DEFAULT '',
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS summaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    note_ids TEXT DEFAULT '',
                    days INTEGER DEFAULT 1,
                    created_at TEXT NOT NULL
                );
            """)

    # ---- 笔记 CRUD ----

    def add_note(self, note: ReadingNote) -> int:
        with self._get_conn() as conn:
            cursor = conn.execute(
                "INSERT INTO reading_notes (content, book_name, note_type, tags, created_at) VALUES (?, ?, ?, ?, ?)",
                (note.content, note.book_name, note.note_type, note.tags, note.created_at),
            )
            return cursor.lastrowid

    def get_note(self, note_id: int) -> Optional[ReadingNote]:
        with self._get_conn() as conn:
            row = conn.execute("SELECT * FROM reading_notes WHERE id = ?", (note_id,)).fetchone()
        if row:
            return ReadingNote(
                id=row["id"],
                content=row["content"],
                book_name=row["book_name"],
                note_type=row["note_type"],
                tags=row["tags"],
                created_at=row["created_at"],
            )
        return None

    def get_notes_by_days(self, days: int = 1) -> list[ReadingNote]:
        with self._get_conn() as conn:
            cutoff = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
            rows = conn.execute(
                "SELECT * FROM reading_notes WHERE created_at >= ? ORDER BY created_at DESC",
                (cutoff,),
            ).fetchall()
        return [
            ReadingNote(
                id=r["id"],
                content=r["content"],
                book_name=r["book_name"],
                note_type=r["note_type"],
                tags=r["tags"],
                created_at=r["created_at"],
            )
            for r in rows
        ]

    def get_recent_notes(self, limit: int = 20) -> list[ReadingNote]:
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM reading_notes ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            ReadingNote(
                id=r["id"],
                content=r["content"],
                book_name=r["book_name"],
                note_type=r["note_type"],
                tags=r["tags"],
                created_at=r["created_at"],
            )
            for r in rows
        ]

    def get_note_count(self) -> int:
        with self._get_conn() as conn:
            return conn.execute("SELECT COUNT(*) FROM reading_notes").fetchone()[0]

    def delete_note(self, note_id: int) -> bool:
        with self._get_conn() as conn:
            cursor = conn.execute("DELETE FROM reading_notes WHERE id = ?", (note_id,))
            return cursor.rowcount > 0

    # ---- 总结 CRUD ----

    def add_summary(self, summary: Summary) -> int:
        with self._get_conn() as conn:
            cursor = conn.execute(
                "INSERT INTO summaries (content, note_ids, days, created_at) VALUES (?, ?, ?, ?)",
                (summary.content, summary.note_ids, summary.days, summary.created_at),
            )
            return cursor.lastrowid

    def get_latest_summary(self) -> Optional[Summary]:
        with self._get_conn() as conn:
            row = conn.execute(
                "SELECT * FROM summaries ORDER BY created_at DESC LIMIT 1"
            ).fetchone()
        if row:
            return Summary(
                id=row["id"],
                content=row["content"],
                note_ids=row["note_ids"],
                days=row["days"],
                created_at=row["created_at"],
            )
        return None
