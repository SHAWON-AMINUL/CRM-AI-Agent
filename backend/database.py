"""
database.py — SQLite setup for CRM Agent
Uses Python built-in sqlite3. No external packages required.
Initializes crm.db with the leads table on first import.
"""

import sqlite3
import os

# crm.db lives next to this file (inside backend/)
DB_PATH = os.path.join(os.path.dirname(__file__), "crm.db")


def get_connection():
    """Return a new SQLite connection to crm.db."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Rows behave like dicts
    return conn


def init_db():
    """
    Create the leads table if it does not already exist.
    Safe to call multiple times (idempotent).

    Schema:
        id      INTEGER PRIMARY KEY AUTOINCREMENT
        name    TEXT    NOT NULL
        email   TEXT
        phone   TEXT
        status  TEXT    DEFAULT 'new'
    """
    conn = get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                name    TEXT    NOT NULL,
                email   TEXT    DEFAULT '',
                phone   TEXT    DEFAULT '',
                status  TEXT    DEFAULT 'new'
            )
        """)
        conn.commit()
        print(f"[DB] crm.db initialized at: {DB_PATH}")
    finally:
        conn.close()


# Auto-initialize when this module is first imported
init_db()
