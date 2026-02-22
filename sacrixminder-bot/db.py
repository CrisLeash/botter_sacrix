# db.py — tiny SQLite layer for your bot
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path("remindme.sqlite")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,   -- Telegram user id
            chat_id INTEGER NOT NULL,      -- where to DM reminders
            tz TEXT DEFAULT 'UTC'          -- IANA timezone
        )""")
        conn.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            run_at_utc TEXT NOT NULL,      -- ISO datetime in UTC
            status TEXT NOT NULL DEFAULT 'scheduled',  -- scheduled|sent|canceled
            created_at_utc TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(user_id)
        )""")

def upsert_user(user_id: int, chat_id: int):
    with get_conn() as conn:
        conn.execute("""
        INSERT INTO users(user_id, chat_id) VALUES(?, ?)
        ON CONFLICT(user_id) DO UPDATE SET chat_id=excluded.chat_id
        """, (user_id, chat_id))

def set_timezone(user_id: int, tz: str):
    with get_conn() as conn:
        conn.execute("UPDATE users SET tz=? WHERE user_id=?", (tz, user_id))

def get_user(user_id: int):
    with get_conn() as conn:
        cur = conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
        return cur.fetchone()

def add_reminder(user_id: int, text: str, run_at_utc):
    with get_conn() as conn:
        cur = conn.execute("""
        INSERT INTO reminders(user_id, text, run_at_utc, status, created_at_utc)
        VALUES(?, ?, ?, 'scheduled', ?)
        """, (user_id, text, run_at_utc.isoformat(), datetime.utcnow().isoformat()))
        return cur.lastrowid

def list_upcoming(user_id: int, limit: int = 20):
    with get_conn() as conn:
        cur = conn.execute("""
        SELECT * FROM reminders
        WHERE user_id=? AND status='scheduled'
        ORDER BY run_at_utc ASC LIMIT ?
        """, (user_id, limit))
        return cur.fetchall()

def cancel_reminder(reminder_id: int, user_id: int) -> bool:
    with get_conn() as conn:
        cur = conn.execute("""
        UPDATE reminders SET status='canceled'
        WHERE id=? AND user_id=?
        """, (reminder_id, user_id))
        return cur.rowcount > 0

def mark_sent(reminder_id: int):
    with get_conn() as conn:
        conn.execute("UPDATE reminders SET status='sent' WHERE id=?", (reminder_id,))
