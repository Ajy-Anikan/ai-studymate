import sqlite3
from datetime import datetime, timezone
from typing import Any

DB_PATH = "studymate.db"


def init_db() -> None:
    """Create the quiz_results table if it does not exist."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS quiz_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                topic TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                weak_areas TEXT NOT NULL
            )
            """
        )
        conn.commit()


def insert_quiz_result(
    topic: str,
    score: int,
    total: int,
    weak_areas: str,
) -> None:
    """Insert a completed quiz result into SQLite."""
    init_db()
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO quiz_results (timestamp, topic, score, total, weak_areas)
            VALUES (?, ?, ?, ?, ?)
            """,
            (timestamp, topic, score, total, weak_areas),
        )
        conn.commit()


def fetch_quiz_results() -> list[dict[str, Any]]:
    """Fetch all quiz results ordered by most recent first."""
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT id, timestamp, topic, score, total, weak_areas FROM quiz_results ORDER BY id DESC"
        ).fetchall()
    return [dict(row) for row in rows]
