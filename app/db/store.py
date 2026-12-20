"""Lightweight SQLite store for EduNexa EMS tenants and registrations."""

import sqlite3
from typing import Any

from app.core.config import Config


def get_connection() -> sqlite3.Connection:
    Config.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tenants (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                inst_type TEXT NOT NULL DEFAULT 'School',
                country TEXT NOT NULL DEFAULT 'India',
                state TEXT NOT NULL DEFAULT 'Gujarat',
                city TEXT NOT NULL DEFAULT 'Surat',
                domain TEXT DEFAULT '',
                capacity INTEGER NOT NULL DEFAULT 500,
                plan TEXT NOT NULL DEFAULT 'Per-Student Plan',
                status TEXT NOT NULL DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def list_tenants() -> list[dict[str, Any]]:
    init_db()
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM tenants ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]


def create_tenant(data: dict[str, Any]) -> dict[str, Any]:
    init_db()
    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO tenants (name, inst_type, country, state, city, domain, capacity, plan, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["name"].strip(),
                data.get("inst_type", "School"),
                data.get("country", "India"),
                data.get("state", "Gujarat"),
                data.get("city", "Surat"),
                data.get("domain", ""),
                int(data.get("capacity", 500)),
                data.get("plan", "Per-Student Plan"),
                data.get("status", "Pending"),
            ),
        )
        row = conn.execute("SELECT * FROM tenants WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


def approve_tenant(tenant_id: int) -> dict[str, Any] | None:
    init_db()
    with get_connection() as conn:
        conn.execute("UPDATE tenants SET status = 'Approved' WHERE id = ?", (tenant_id,))
        row = conn.execute("SELECT * FROM tenants WHERE id = ?", (tenant_id,)).fetchone()
    return dict(row) if row else None
