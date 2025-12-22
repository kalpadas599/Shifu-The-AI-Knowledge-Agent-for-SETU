# backend/db.py
import os
import sqlite3
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "shifu.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS conversations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        started_at TEXT NOT NULL,
        inferred_name TEXT,
        inferred_email TEXT,
        inferred_phone TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER NOT NULL,
        role TEXT NOT NULL,          -- user / assistant
        content TEXT NOT NULL,
        intent TEXT,                 -- optional inferred intent
        timestamp TEXT NOT NULL,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS daily_reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        report_date TEXT NOT NULL,
        summary TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()

def get_or_create_conversation(session_id: str) -> int:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id FROM conversations WHERE session_id = ?", (session_id,))
    row = cur.fetchone()
    if row:
        conv_id = row["id"]
    else:
        now = datetime.utcnow().isoformat()
        cur.execute(
            "INSERT INTO conversations (session_id, started_at) VALUES (?, ?)",
            (session_id, now)
        )
        conv_id = cur.lastrowid
    conn.commit()
    conn.close()
    return conv_id

def log_message(conversation_id: int, role: str, content: str, intent: str | None = None):
    conn = get_conn()
    cur = conn.cursor()
    now = datetime.utcnow().isoformat()
    cur.execute(
        "INSERT INTO messages (conversation_id, role, content, intent, timestamp) VALUES (?, ?, ?, ?, ?)",
        (conversation_id, role, content, intent, now)
    )
    conn.commit()
    conn.close()

def update_conversation_contact(conversation_id: int, name: str | None, email: str | None, phone: str | None):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE conversations
        SET inferred_name = COALESCE(inferred_name, ?),
            inferred_email = COALESCE(inferred_email, ?),
            inferred_phone = COALESCE(inferred_phone, ?)
        WHERE id = ?
        """,
        (name, email, phone, conversation_id)
    )
    conn.commit()
    conn.close()

def save_daily_report(report_date: str, summary: str):
    conn = get_conn()
    cur = conn.cursor()
    now = datetime.utcnow().isoformat()
    cur.execute(
        "INSERT INTO daily_reports (report_date, summary, created_at) VALUES (?, ?, ?)",
        (report_date, summary, now)
    )
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
