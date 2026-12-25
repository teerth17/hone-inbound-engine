"""SQLite storage: fictional leads + audit log, seeded on startup."""
from __future__ import annotations

import os
import sqlite3

from .audit import init_audit, log_event
from .models import Lead, LeadKind
from .seed_data import SEED_LEADS

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "engine.db")


def connect(path: str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def seed(conn: sqlite3.Connection) -> None:
    conn.executescript(
        "DROP TABLE IF EXISTS leads; DROP TABLE IF EXISTS audit;"
        "CREATE TABLE leads (id INTEGER PRIMARY KEY, company TEXT, title TEXT,"
        " claimed INTEGER, evidence INTEGER, email TEXT, kind TEXT, industry TEXT);"
    )
    init_audit(conn)
    conn.executemany(
        "INSERT INTO leads(company, title, claimed, evidence, email, kind, industry)"
        " VALUES (?, ?, ?, ?, ?, ?, ?)",
        [
            (l.company, l.title, l.claimed_employees, l.evidence_employees,
             l.email, l.kind.value, l.industry)
            for l in SEED_LEADS
        ],
    )
    conn.commit()
    for event, detail in [
        ("engine.bootstrapped", "SOP + 50 fictional past leads ingested; 4 known unknowns raised"),
        ("inbox.correction", "AE corrected 2 of 10 simulated decisions; preferences saved"),
        ("lead.escalated", "TinyCo: claimed 500 staff, evidence 12 — auto-route refused"),
        ("replay.blocked", "Scoring change v2 regressed past traps — promotion blocked"),
    ]:
        log_event(conn, event, detail)


def load_leads(conn: sqlite3.Connection) -> list[Lead]:
    rows = conn.execute("SELECT * FROM leads ORDER BY id").fetchall()
    return [
        Lead(
            company=r["company"], title=r["title"],
            claimed_employees=r["claimed"], evidence_employees=r["evidence"],
            email=r["email"], kind=LeadKind(r["kind"]), industry=r["industry"],
        )
        for r in rows
    ]
