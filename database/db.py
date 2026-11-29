"""SQLite persistence for approved opportunities."""

import sqlite3
from config import DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS opportunities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                organization TEXT,
                location TEXT,
                eligibility TEXT,
                deadline TEXT,
                source_url TEXT NOT NULL UNIQUE,
                fit_reason TEXT,
                status TEXT NOT NULL DEFAULT 'Saved',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def save_opportunity(opportunity: dict) -> bool:
    """Save an opportunity. Returns False if its source URL already exists."""
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT OR IGNORE INTO opportunities
            (title, organization, location, eligibility, deadline, source_url, fit_reason)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                opportunity.get("title", "Untitled opportunity"),
                opportunity.get("organization", "Unknown"),
                opportunity.get("location", "Not specified"),
                opportunity.get("eligibility", "Not specified"),
                opportunity.get("deadline", "Not specified"),
                opportunity["source_url"],
                opportunity.get("fit_reason", ""),
            ),
        )
        return cursor.rowcount > 0


def get_saved_opportunities() -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM opportunities ORDER BY created_at DESC"
        ).fetchall()
    return [dict(row) for row in rows]
