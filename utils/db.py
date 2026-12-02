import sqlite3
import os
from datetime import datetime

# Database file path: leads.db inside the project's data/ folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "leads.db")


def get_connection():
    """Open a connection to the database."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the tables if they do not exist yet."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            interest TEXT,
            message TEXT,
            created_at TEXT NOT NULL,
            status TEXT DEFAULT 'New'
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS chat_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_msg TEXT NOT NULL,
            bot_reply TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    # Migration: add the status column if the table was created earlier without it
    try:
        cur.execute("ALTER TABLE leads ADD COLUMN status TEXT DEFAULT 'New'")
    except sqlite3.OperationalError:
        pass  # column already exists
    conn.commit()
    conn.close()


def add_lead(name, email, phone, interest, message):
    """Save a new lead (status starts as 'New')."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO leads (name, email, phone, interest, message, created_at, status) "
        "VALUES (?, ?, ?, ?, ?, ?, 'New')",
        (name, email, phone, interest, message,
         datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def get_leads():
    """Return all leads (newest first)."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM leads ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_lead_status(lead_id, status):
    """Change the status of one lead."""
    conn = get_connection()
    conn.execute("UPDATE leads SET status = ? WHERE id = ?", (status, lead_id))
    conn.commit()
    conn.close()


def delete_lead(lead_id):
    """Delete one lead."""
    conn = get_connection()
    conn.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
    conn.commit()
    conn.close()


def log_chat(user_msg, bot_reply):
    """Save one chat exchange (question + reply)."""
    conn = get_connection()
    conn.execute(
        "INSERT INTO chat_logs (user_msg, bot_reply, created_at) VALUES (?, ?, ?)",
        (user_msg, bot_reply, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def get_chat_logs():
    """Return all chat logs (newest first)."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM chat_logs ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]