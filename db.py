"""Shared data layer. Both the agent and the dashboard read/write here."""
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "clinic.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_phone TEXT NOT NULL,
            service TEXT NOT NULL,
            slot_time TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'confirmed',
            created_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_phone TEXT NOT NULL,
            direction TEXT NOT NULL,   -- 'in' or 'out'
            text TEXT NOT NULL,
            response_seconds REAL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def add_booking(name, phone, service, slot_time, status="confirmed"):
    conn = get_conn()
    conn.execute(
        "INSERT INTO bookings (customer_name, customer_phone, service, slot_time, status, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (name, phone, service, slot_time, status, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def log_message(phone, direction, text, response_seconds=None):
    conn = get_conn()
    conn.execute(
        "INSERT INTO messages (customer_phone, direction, text, response_seconds, created_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (phone, direction, text, response_seconds, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_bookings():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM bookings ORDER BY slot_time").fetchall()
    conn.close()
    return rows


def get_messages():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM messages ORDER BY created_at").fetchall()
    conn.close()
    return rows