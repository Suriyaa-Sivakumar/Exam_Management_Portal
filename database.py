import os
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = Path(os.environ.get("EMP_DATABASE_PATH", DATABASE_DIR / "emp.db"))
SCHEMA_PATH = BASE_DIR / "schema.sql"


def get_db_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _backup_before_migration():
    """Keep a copy of an existing database before changing its structure."""
    if DATABASE_PATH.exists() and DATABASE_PATH.stat().st_size:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = DATABASE_PATH.with_name(
            DATABASE_PATH.stem + "_before_migration_" + stamp + DATABASE_PATH.suffix
        )
        # Do not overwrite a previous backup if initialization runs twice.
        if not backup_path.exists():
            shutil.copy2(DATABASE_PATH, backup_path)
        return backup_path
    return None


def _add_missing_columns(connection):
    """Add columns introduced by newer versions without deleting existing rows."""
    required_columns = {
        "users": {
            "is_active": "INTEGER DEFAULT 1",
            "created_at": "TEXT",
        },
        "examiner_profiles": {
            "qualification": "TEXT",
            "specialization": "TEXT",
            "experience_years": "INTEGER DEFAULT 0",
            "approval_status": "TEXT DEFAULT 'pending'",
        },
        "courses": {
            "description": "TEXT",
            "is_active": "INTEGER DEFAULT 1",
        },
        "examinations": {
            "exam_type": "TEXT NOT NULL DEFAULT 'Regular'",
            "description": "TEXT",
            "duration_minutes": "INTEGER NOT NULL DEFAULT 30",
            "total_marks": "REAL NOT NULL DEFAULT 100",
            "status": "TEXT DEFAULT 'draft'",
            "slot_creation_start": "TEXT",
            "slot_creation_end": "TEXT",
            "booking_start": "TEXT",
            "booking_end": "TEXT",
            "exam_start": "TEXT",
            "exam_end": "TEXT",
            "created_at": "TEXT",
        },
        "examination_rubrics": {
            "criterion_description": "TEXT",
            "max_marks": "REAL NOT NULL DEFAULT 1",
        },
        "examination_slots": {
            "start_time": "TEXT",
            "end_time": "TEXT",
            "capacity": "INTEGER NOT NULL DEFAULT 1",
            "status": "TEXT DEFAULT 'available'",
        },
        "bookings": {
            "status": "TEXT DEFAULT 'booked'",
            "booked_at": "TEXT",
            "cancelled_at": "TEXT",
        },
        "evaluations": {
            "total_marks_awarded": "REAL DEFAULT 0",
            "remarks": "TEXT",
            "is_published": "INTEGER DEFAULT 0",
            "submitted_at": "TEXT",
        },
        "booking_history": {
            "action": "TEXT DEFAULT 'legacy'",
            "old_slot_id": "INTEGER",
            "new_slot_id": "INTEGER",
            "changed_by": "INTEGER",
            "note": "TEXT",
            "changed_at": "TEXT",
        },
        "examiner_reassignment_history": {
            "old_examiner_id": "INTEGER",
            "new_examiner_id": "INTEGER",
            "changed_by": "INTEGER",
            "changed_at": "TEXT",
        },
    }

    for table, columns in required_columns.items():
        present = {
            row["name"] for row in
            connection.execute("PRAGMA table_info(" + table + ")").fetchall()
        }
        if not present:
            continue
        for column, definition in columns.items():
            if column not in present:
                connection.execute(
                    "ALTER TABLE " + table + " ADD COLUMN " + column + " " + definition
                )



def _database_needs_migration(connection):
    required = {
        "users": {"is_active", "created_at"},
        "examiner_profiles": {"qualification", "specialization", "experience_years", "approval_status"},
        "courses": {"description", "is_active"},
        "examinations": {
            "exam_type", "description", "duration_minutes", "total_marks", "status",
            "slot_creation_start", "slot_creation_end", "booking_start", "booking_end",
            "exam_start", "exam_end", "created_at"
        },
        "examination_rubrics": {"criterion_description", "max_marks"},
        "examination_slots": {"start_time", "end_time", "capacity", "status"},
        "bookings": {"status", "booked_at", "cancelled_at"},
        "evaluations": {"total_marks_awarded", "remarks", "is_published", "submitted_at"},
        "evaluation_scores": {"evaluation_id", "rubric_id", "marks_awarded"},
        "booking_history": {"booking_id", "action"},
        "examiner_reassignment_history": {"slot_id", "old_examiner_id", "new_examiner_id"},
    }
    for table, expected in required.items():
        rows = connection.execute("PRAGMA table_info(" + table + ")").fetchall()
        present = {row["name"] for row in rows}
        if not expected.issubset(present):
            return True
    return False


def initialize_database():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    existed = DATABASE_PATH.exists() and DATABASE_PATH.stat().st_size > 0
    connection = get_db_connection()
    try:
        # Back up only when an existing schema actually needs upgrading.
        if existed and _database_needs_migration(connection):
            _backup_before_migration()
        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            connection.executescript(file.read())
        _add_missing_columns(connection)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
