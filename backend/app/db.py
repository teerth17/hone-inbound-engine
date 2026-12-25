"""SQLite storage: fictional leads + audit log, seeded on startup."""
from __future__ import annotations

import os
import sqlite3

from .audit import init_audit, log_event
from .models import Lead, LeadKind
from .seed_data import SEED_LEADS

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "engine.db")


import json
from .scoring import score_lead


def connect(path=None):
    conn = sqlite3.connect(path or os.getenv("DB_PATH", DB_PATH), timeout=10, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def insert_lead(conn, lead):
    return conn.execute(
        "INSERT INTO leads(company,title,claimed,evidence,email,kind,industry) VALUES (?,?,?,?,?,?,?)",
        (lead.company, lead.title, lead.claimed_employees, lead.evidence_employees,
         lead.email, lead.kind.value, lead.industry)
    ).lastrowid


def snapshot(conn, pk, lead, origin, simulation="success"):
    score = score_lead(lead).as_dict()
    state = score["decision"]
    conn.execute("INSERT INTO decisions(lead_id,origin,score,state) VALUES (?,?,?,?)",
                 (pk, origin, json.dumps(score), state))
    log_event(conn, "lead." + state, f"#{pk} {lead.company} ({origin}) score {score['score']}")
    if state == "routed" and origin == "runtime":
        deliver(conn, pk, simulation)


def deliver(conn, pk, simulation="success"):
    if simulation != "success":
        conn.execute("UPDATE decisions SET delivery=? WHERE lead_id=?", (simulation, pk))
        log_event(conn, "crm." + simulation, f"#{pk} simulated, retry required")
        return
    conn.execute("INSERT INTO crm(lead_id) VALUES (?)", (pk,))
    conn.execute("UPDATE decisions SET delivery='delivered' WHERE lead_id=?", (pk,))
    log_event(conn, "crm.delivered", f"#{pk} simulated")


def seed(conn):
    with conn:
        conn.execute("BEGIN IMMEDIATE")
        fresh = not conn.execute("SELECT 1 FROM sqlite_master WHERE name='leads'").fetchone()
        conn.execute("""CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY, company TEXT, title TEXT, claimed INTEGER,
            evidence INTEGER, email TEXT, kind TEXT, industry TEXT)""")
        init_audit(conn)
        conn.execute("""CREATE TABLE IF NOT EXISTS decisions (
            lead_id INTEGER PRIMARY KEY REFERENCES leads, origin TEXT NOT NULL,
            score TEXT NOT NULL, state TEXT NOT NULL, delivery TEXT DEFAULT 'none')""")
        conn.execute("CREATE TABLE IF NOT EXISTS crm (lead_id INTEGER PRIMARY KEY REFERENCES leads)")
        conn.execute("""CREATE TABLE IF NOT EXISTS requests (
            key TEXT PRIMARY KEY, payload TEXT NOT NULL, lead_id INTEGER UNIQUE REFERENCES leads)""")
        if fresh:
            for lead in SEED_LEADS:
                insert_lead(conn, lead)
        for row in conn.execute("SELECT * FROM leads WHERE id NOT IN (SELECT lead_id FROM decisions)").fetchall():
            lead = unpack(row)
            snapshot(conn, row["id"], lead, "seed" if lead in SEED_LEADS else "legacy")


def unpack(r):
    return Lead(r["company"], r["title"], r["claimed"], r["evidence"],
                r["email"], LeadKind(r["kind"]), r["industry"])


def load_leads(conn):
    return [unpack(r) for r in conn.execute("SELECT * FROM leads ORDER BY id")]


def records(conn, pk=None):
    rows = conn.execute("""SELECT id, company, title, industry, kind,
        claimed AS claimed_employees, evidence AS evidence_employees,
        origin, score, state, delivery FROM leads JOIN decisions ON id=lead_id
        WHERE ? IS NULL OR id=? ORDER BY id DESC""", (pk, pk))
    return [{**dict(r), **json.loads(r["score"])} for r in rows]
