"SQLite persistence for ELARIS profiles, approved opportunities and application progress."""

import json
import sqlite3
from contextlib import contextmanager
from collections.abc import Iterator

from config import DATABASE_PATH
from models.opportunity import normalize_opportunity


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """Open a database connection and always close it after the transaction."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database() -> None:
    """Create tables and migrate earlier ELARIS databases safely."""
    columns = {
        "opportunity_type": "TEXT",
        "work_mode": "TEXT",
        "skills": "TEXT NOT NULL DEFAULT '[]'",
        "compensation": "TEXT",
        "duration": "TEXT",
        "responsibilities": "TEXT",
        "benefits": "TEXT NOT NULL DEFAULT '[]'",
        "application_url": "TEXT",
        "fit_score": "INTEGER",
        "unknowns": "TEXT NOT NULL DEFAULT '[]'",
        "verification_status": "TEXT NOT NULL DEFAULT 'Unverified'",
        "source_evidence": "TEXT",
        "approved_at": "TIMESTAMP",
        "updated_at": "TIMESTAMP",
        "application_date": "TEXT",
        "interview_date": "TEXT",
        "next_action": "TEXT",
        "notes": "TEXT",
        "resume_version": "TEXT",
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
                connection.execute(f"ALTER TABLE opportunities ADD COLUMN {name} {definition}")

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS user_profile (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                data TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def save_opportunity(opportunity: dict) -> bool:
    """Save an explicitly approved opportunity. Returns False for a duplicate URL."""
    item = normalize_opportunity(opportunity)
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT OR IGNORE INTO opportunities (
                title, organization, opportunity_type, location, work_mode,
                eligibility, skills, compensation, duration, responsibilities,
                benefits, application_url, deadline, source_url, source_evidence,
                verification_status, fit_score, fit_reason, unknowns, status,
                approved_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Saved',
                    CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """,
            (
                item["title"], item["organization"], item["opportunity_type"],
                item["location"], item["work_mode"], item["eligibility"],
                json.dumps(item["skills"], ensure_ascii=False), item["compensation"],
                item["duration"], item["responsibilities"],
                json.dumps(item["benefits"], ensure_ascii=False), item["application_url"],
                item["deadline"], item["source_url"], item["source_evidence"],
                item["verification_status"], item["fit_score"], item["fit_reason"],
                json.dumps(item["unknowns"], ensure_ascii=False),
            ),
        )
        return cursor.rowcount > 0


def get_saved_opportunities() -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM opportunities ORDER BY created_at DESC").fetchall()
    results = []
    for row in rows:
        item = dict(row)
        for field in ("skills", "unknowns", "benefits"):
            try:
                item[field] = json.loads(item.get(field) or "[]")
            except (TypeError, json.JSONDecodeError):
                item[field] = []
        results.append(item)
    return results


def update_opportunity_tracking(opportunity_id: int, *, status: str,
                                application_date: str = "", interview_date: str = "",
                                next_action: str = "", notes: str = "",
                                resume_version: str = "") -> None:
    """Update user-managed application progress for one saved opportunity."""
    allowed = {
        "Saved", "Interested", "Preparing", "Ready to apply", "Applied",
        "Assessment", "Interview", "Selected", "Rejected", "Withdrawn", "Expired",
    }
    if status not in allowed:
        raise ValueError("Unsupported application status.")
    with get_connection() as connection:
        connection.execute(
            """
            UPDATE opportunities
            SET status = ?, application_date = ?, interview_date = ?,
                next_action = ?, notes = ?, resume_version = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (status, application_date, interview_date, next_action, notes, resume_version, int(opportunity_id)),
        )


def delete_opportunity(opportunity_id: int) -> bool:
    """Remove an opportunity from the user's shortlist and tracker."""
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM opportunities WHERE id = ?",
            (int(opportunity_id),),
        )
        return cursor.rowcount > 0


def get_profile() -> dict:
    with get_connection() as connection:
        row = connection.execute("SELECT data FROM user_profile WHERE id = 1").fetchone()
    if not row:
        return {}
    try:
        data = json.loads(row["data"])
        return data if isinstance(data, dict) else {}
    except (TypeError, json.JSONDecodeError):
        return {}


def save_profile(profile: dict) -> None:
    """Persist the single local user profile; no external service is called."""
    payload = json.dumps(profile, ensure_ascii=False)
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO user_profile (id, data, updated_at)
            VALUES (1, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(id) DO UPDATE SET data = excluded.data, updated_at = CURRENT_TIMESTAMP
            """,
            (payload,),
        )
