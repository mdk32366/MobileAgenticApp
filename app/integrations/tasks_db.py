"""
SQLite persistence for tasks, orders, and notifications.
Uses a lightweight local DB — no external DB server required.
"""

import json
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "data" / "agent.db"


def _conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    with _conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS tasks (
                id          TEXT PRIMARY KEY,
                task_type   TEXT NOT NULL,
                title       TEXT NOT NULL,
                config      TEXT,
                status      TEXT DEFAULT 'active',
                created_at  TEXT,
                next_run    TEXT
            );
            CREATE TABLE IF NOT EXISTS orders (
                id          TEXT PRIMARY KEY,
                service     TEXT,
                action      TEXT,
                status      TEXT,
                detail      TEXT,
                created_at  TEXT
            );
            CREATE TABLE IF NOT EXISTS notifications (
                id          TEXT PRIMARY KEY,
                message     TEXT,
                type        TEXT,
                read        INTEGER DEFAULT 0,
                created_at  TEXT
            );
            CREATE TABLE IF NOT EXISTS messages (
                id          TEXT PRIMARY KEY,
                role        TEXT,
                content     TEXT,
                created_at  TEXT
            );
        """)


# ── Task operations ──────────────────────────────────────────────────────────

def create_watch_task(task_type: str, title: str, config: dict) -> str:
    init_db()
    task_id = str(uuid.uuid4())[:8]
    with _conn() as conn:
        conn.execute(
            "INSERT INTO tasks VALUES (?,?,?,?,?,?,?)",
            (task_id, task_type, title, json.dumps(config),
             "active", datetime.now().isoformat(), None),
        )
    return task_id


def list_tasks() -> list:
    init_db()
    with _conn() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE status='active' ORDER BY created_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def cancel_task(task_id: str):
    init_db()
    with _conn() as conn:
        conn.execute("UPDATE tasks SET status='cancelled' WHERE id=?", (task_id,))


# ── Order operations ─────────────────────────────────────────────────────────

def add_order(order: dict):
    init_db()
    with _conn() as conn:
        conn.execute(
            "INSERT INTO orders VALUES (?,?,?,?,?,?)",
            (str(uuid.uuid4())[:8], order.get("service"), order.get("action"),
             order.get("status"), order.get("detail"), datetime.now().isoformat()),
        )


def list_orders() -> list:
    init_db()
    with _conn() as conn:
        rows = conn.execute(
            "SELECT * FROM orders ORDER BY created_at DESC LIMIT 50"
        ).fetchall()
    return [dict(r) for r in rows]


# ── Notification operations ──────────────────────────────────────────────────

def add_notification(notif: dict):
    init_db()
    with _conn() as conn:
        conn.execute(
            "INSERT INTO notifications VALUES (?,?,?,?,?)",
            (str(uuid.uuid4())[:8], notif.get("message"),
             notif.get("type", "info"), 0, datetime.now().isoformat()),
        )


def list_notifications() -> list:
    init_db()
    with _conn() as conn:
        rows = conn.execute(
            "SELECT * FROM notifications ORDER BY created_at DESC LIMIT 50"
        ).fetchall()
    return [dict(r) for r in rows]


def mark_all_read():
    init_db()
    with _conn() as conn:
        conn.execute("UPDATE notifications SET read=1")


# Initialise on import
init_db()
