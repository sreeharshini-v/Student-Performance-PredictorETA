import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("students.db")


def connect():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create the table and safely add the university grading columns to older DBs."""
    with connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                study_hours REAL DEFAULT 0,
                attendance REAL NOT NULL,
                previous_marks REAL DEFAULT 0,
                assignment_score REAL DEFAULT 0,
                internal_marks REAL DEFAULT 0,
                prediction TEXT DEFAULT '',
                confidence REAL DEFAULT 0,
                estimated_score REAL DEFAULT 0,
                model TEXT DEFAULT 'University grading calculator',
                internal_60 REAL,
                end_sem_40 REAL,
                total_marks REAL,
                letter_grade TEXT,
                grade_point INTEGER,
                description TEXT,
                result_status TEXT DEFAULT 'Regular',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        existing = {row[1] for row in con.execute("PRAGMA table_info(predictions)")}
        additions = {
            "internal_60": "REAL",
            "end_sem_40": "REAL",
            "total_marks": "REAL",
            "letter_grade": "TEXT",
            "grade_point": "INTEGER",
            "description": "TEXT",
            "result_status": "TEXT DEFAULT 'Regular'",
        }
        for column, definition in additions.items():
            if column not in existing:
                con.execute(f"ALTER TABLE predictions ADD COLUMN {column} {definition}")


def save_grade_record(name, attendance, internal_60, end_sem_40, result):
    with connect() as con:
        cursor = con.execute("""
            INSERT INTO predictions
            (name, attendance, internal_marks, prediction, confidence,
             estimated_score, model, internal_60, end_sem_40, total_marks,
             letter_grade, grade_point, description, result_status)
            VALUES (?, ?, ?, ?, 100, ?, 'University grading calculator', ?, ?, ?, ?, ?, ?, ?)
        """, (
            name, attendance, internal_60, result["letter_grade"],
            result["total_marks"], internal_60, end_sem_40, result["total_marks"],
            result["letter_grade"], result["grade_point"], result["description"],
            result["result_status"]
        ))
        return cursor.lastrowid


def get_recent_predictions(limit=100):
    with connect() as con:
        return con.execute(
            "SELECT * FROM predictions WHERE total_marks IS NOT NULL OR letter_grade IN ('I', 'AU', 'W', 'AB') ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()


def get_dashboard_stats():
    with connect() as con:
        total = con.execute(
            "SELECT COUNT(*) FROM predictions WHERE total_marks IS NOT NULL"
        ).fetchone()[0]
        avg = con.execute(
            "SELECT AVG(total_marks) FROM predictions WHERE total_marks IS NOT NULL"
        ).fetchone()[0]
        fail = con.execute(
            "SELECT COUNT(*) FROM predictions WHERE letter_grade='F'"
        ).fetchone()[0]
        rows = con.execute("""
            SELECT letter_grade, COUNT(*) AS count FROM predictions
            WHERE total_marks IS NOT NULL GROUP BY letter_grade
        """).fetchall()
    counts = {grade: 0 for grade in ["O", "A+", "A", "B+", "B", "C", "P", "F"]}
    for row in rows:
        if row["letter_grade"] in counts:
            counts[row["letter_grade"]] = row["count"]
    return {
        "total": total,
        "average": round(avg, 1) if avg is not None else 0,
        "fail": fail,
        "counts": counts,
    }
