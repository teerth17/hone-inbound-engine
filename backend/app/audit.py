"""Audit log: every decision, correction, and escalation, with evidence.

If an Engine acts for weeks inside a customer's systems, "why did it do
that?" must always have a logged answer. SQLite is enough for the proof.
"""
from __future__ import annotations

import sqlite3
from contextvars import ContextVar

trace = ContextVar("trace", default="startup")
from datetime import datetime, timezone


def init_audit(conn: sqlite3.Connection) -> None:
    conn.execute(
        "CREATE TABLE IF NOT EXISTS audit ("
        "id INTEGER PRIMARY KEY, ts TEXT, event TEXT, detail TEXT)"
    )


def log_event(conn: sqlite3.Connection, event: str, detail: str) -> None:
    conn.execute(
        "INSERT INTO audit(ts, event, detail) VALUES (?, ?, ?)",
        (datetime.now(timezone.utc).isoformat(timespec="seconds"), event, f"{detail} [{trace.get()}]"),
    )



def recent_events(conn: sqlite3.Connection, limit: int = 12) -> list[dict]:
    rows = conn.execute(
        "SELECT id, ts, event, detail FROM audit ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    return [dict(r) for r in rows]
