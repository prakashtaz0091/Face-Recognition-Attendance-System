"""SQLite storage for students and attendance records."""
import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "attendance.db")


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS students (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no    TEXT NOT NULL UNIQUE,
                name       TEXT NOT NULL,
                class_name TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS attendance (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                date       TEXT NOT NULL,
                time       TEXT NOT NULL,
                UNIQUE (student_id, date),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
            );
            """
        )


def roll_exists(roll_no):
    with _connect() as conn:
        row = conn.execute("SELECT 1 FROM students WHERE roll_no = ?", (roll_no,)).fetchone()
    return row is not None


def add_student(roll_no, name, class_name):
    """Insert a student and return the new student id."""
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO students (roll_no, name, class_name, created_at) VALUES (?, ?, ?, ?)",
            (roll_no, name, class_name, datetime.now().isoformat(timespec="seconds")),
        )
        return cur.lastrowid


def get_student(student_id):
    with _connect() as conn:
        return conn.execute("SELECT * FROM students WHERE id = ?", (student_id,)).fetchone()


def mark_attendance(student_id):
    """Mark present for today. Returns True if newly marked, False if already marked."""
    now = datetime.now()
    try:
        with _connect() as conn:
            conn.execute(
                "INSERT INTO attendance (student_id, date, time) VALUES (?, ?, ?)",
                (student_id, now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S")),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def get_today_attendance():
    today = datetime.now().strftime("%Y-%m-%d")
    with _connect() as conn:
        return conn.execute(
            """SELECT s.roll_no, s.name, s.class_name, a.time
               FROM attendance a JOIN students s ON s.id = a.student_id
               WHERE a.date = ? ORDER BY a.time DESC""",
            (today,),
        ).fetchall()


def get_today_marked_ids():
    today = datetime.now().strftime("%Y-%m-%d")
    with _connect() as conn:
        rows = conn.execute("SELECT student_id FROM attendance WHERE date = ?", (today,)).fetchall()
    return {r["student_id"] for r in rows}


def get_attendance(date=None):
    """Attendance rows for one date (YYYY-MM-DD), or all dates if date is None."""
    query = """SELECT a.date, s.roll_no, s.name, s.class_name, a.time
               FROM attendance a JOIN students s ON s.id = a.student_id"""
    params = ()
    if date:
        query += " WHERE a.date = ?"
        params = (date,)
    query += " ORDER BY a.date DESC, s.class_name, CAST(s.roll_no AS INTEGER), s.roll_no"
    with _connect() as conn:
        return conn.execute(query, params).fetchall()