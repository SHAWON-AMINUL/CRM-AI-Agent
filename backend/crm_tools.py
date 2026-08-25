"""
crm_tools.py — CRM Database CRUD Functions
Direct SQLite interactions using Python's built-in sqlite3.
"""

from database import get_connection


def create_lead(name: str, email: str = "", phone: str = "", status: str = "new") -> dict:
    """Create a new lead in SQLite database."""
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO leads (name, email, phone, status) VALUES (?, ?, ?, ?)",
            (name, email, phone, status)
        )
        conn.commit()
        lead_id = cur.lastrowid
        return get_lead(lead_id)
    finally:
        conn.close()


def get_all_leads() -> list:
    """Fetch all leads from SQLite database."""
    conn = get_connection()
    try:
        cur = conn.execute("SELECT id, name, email, phone, status FROM leads")
        rows = cur.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_lead(lead_id: int):
    """Fetch a single lead by ID."""
    conn = get_connection()
    try:
        cur = conn.execute("SELECT id, name, email, phone, status FROM leads WHERE id = ?", (lead_id,))
        row = cur.fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update_lead(lead_id: int, name: str = None, email: str = None, phone: str = None, status: str = None):
    """Update fields for an existing lead by ID."""
    conn = get_connection()
    try:
        existing = get_lead(lead_id)
        if not existing:
            return None

        new_name = name if name is not None else existing["name"]
        new_email = email if email is not None else existing["email"]
        new_phone = phone if phone is not None else existing["phone"]
        new_status = status if status is not None else existing["status"]

        conn.execute(
            "UPDATE leads SET name = ?, email = ?, phone = ?, status = ? WHERE id = ?",
            (new_name, new_email, new_phone, new_status, lead_id)
        )
        conn.commit()
        return get_lead(lead_id)
    finally:
        conn.close()


def delete_lead(lead_id: int) -> bool:
    """Delete a lead by ID. Returns True if deleted, False if not found."""
    conn = get_connection()
    try:
        cur = conn.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()


def get_leads_by_status(status: str) -> list:
    """Fetch leads matching a specific status directly in SQLite query."""
    conn = get_connection()
    try:
        cur = conn.execute(
            "SELECT id, name, email, phone, status FROM leads WHERE LOWER(status) = LOWER(?)",
            (status.strip(),)
        )
        rows = cur.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def count_leads_by_status(status: str) -> dict:
    """Count number of leads matching a status directly in SQLite query."""
    conn = get_connection()
    try:
        cur = conn.execute(
            "SELECT COUNT(*) as count FROM leads WHERE LOWER(status) = LOWER(?)",
            (status.strip(),)
        )
        row = cur.fetchone()
        count_val = row["count"] if row else 0
        return {"status": status.capitalize(), "count": count_val}
    finally:
        conn.close()


def search_leads_by_name(name: str) -> list:
    """Search leads matching a name substring directly in SQLite query."""
    conn = get_connection()
    try:
        query = f"%{name.strip()}%"
        cur = conn.execute(
            "SELECT id, name, email, phone, status FROM leads WHERE LOWER(name) LIKE LOWER(?)",
            (query,)
        )
        rows = cur.fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()

