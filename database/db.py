"""SQLite persistence for opportunities explicitly approved by the student."""

import json
import sqlite3

from config import DATABASE_PATH
from models.opportunity import normalize_opportunity


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    """Create the table and safely add fields to databases from earlier versions."""
    columns = {
        "opportunity_type": "TEXT",
        "work_mode": "TEXT",
        "skills": "TEXT NOT NULL DEFAULT '[]'",
        "compensation": "TEXT",
        "fit_score": "INTEGER",
        "unknowns": "TEXT NOT NULL DEFAULT '[]'",
        "verification_status": "TEXT NOT NULL DEFAULT 'Unverified'",
        "source_evidence": "TEXT",
        "approved_at": "TIMESTAMP",
        "updated_at": "TIMESTAMP",
    }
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
        existing = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(opportunities)").fetchall()
        }
        for name, definition in columns.items():
            if name not in existing:
                connection.execute(
                    f"ALTER TABLE opportunities ADD COLUMN {name} {definition}"
                )


def save_opportunity(opportunity: dict) -> bool:
    """Save an approved opportunity. Returns False when its URL already exists."""
    item = normalize_opportunity(opportunity)
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT OR IGNORE INTO opportunities (
                title, organization, opportunity_type, location, work_mode,
                eligibility, skills, compensation, deadline, source_url,
                source_evidence, verification_status, fit_score, fit_reason,
                unknowns, status, approved_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Saved',
                    CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """,
            (
                item["title"],
                item["organization"],
                item["opportunity_type"],
                item["location"],
                item["work_mode"],
                item["eligibility"],
                json.dumps(item["skills"], ensure_ascii=False),
                item["compensation"],
                item["deadline"],
                item["source_url"],
                item["source_evidence"],
                item["verification_status"],
                item["fit_score"],
                item["fit_reason"],
                json.dumps(item["unknowns"], ensure_ascii=False),
            ),
        )
        return cursor.rowcount > 0


def get_saved_opportunities() -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM opportunities ORDER BY created_at DESC"
        ).fetchall()
    results = []
    for row in rows:
        item = dict(row)
        for field in ("skills", "unknowns"):
            try:
                item[field] = json.loads(item.get(field) or "[]")
            except (TypeError, json.JSONDecodeError):
                item[field] = []
        results.append(item)
    return results
