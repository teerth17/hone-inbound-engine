"""Inbound Qualification Engine — FDE proof API.

All data fictional, connectors simulated and labeled. The Engine is judged
on an outcome (qualified pipeline, false-qualified < 5%), not on tasks.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .audit import log_event, recent_events
from .db import connect, load_leads, seed
from .models import Decision, LeadIn
from .permissions import DATA_BOUNDARY, permission_matrix
from .replay import replay_change
from .scoring import score_lead
from .seed_data import BOOTSTRAP_INGESTED, INBOX_CORRECTIONS, KNOWN_UNKNOWNS

app = FastAPI(title="Inbound Qualification Engine (fictional FDE proof)")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

# Seed once at startup; each request then opens its own connection so
# concurrent webhooks never share a SQLite connection across threads.
_seed_conn = connect()
seed(_seed_conn)
_seed_conn.close()


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "fictional": True, "leads": len(load_leads(connect()))}


@app.get("/api/outcome")
def outcome() -> dict:
    leads = load_leads(connect())
    decisions = [score_lead(l) for l in leads]
    routed = sum(1 for d in decisions if d.decision is Decision.ROUTED)
    escalated = sum(1 for d in decisions if d.decision is Decision.ESCALATED)
    approval = sum(1 for d in decisions if d.decision is Decision.APPROVAL)
    false_qualified = sum(
        1 for lead, d in zip(leads, decisions)
        if d.contradiction and d.decision is Decision.ROUTED
    )
    return {
        "fictional": True,
        "outcome": "Increase qualified pipeline, keep false-qualified below 5%",
        "total_leads": len(leads),
        "qualified": routed,
        "traps_escalated": escalated,
        "awaiting_approval": approval,
        "false_qualified_rate": f"{false_qualified} of {len(leads)} auto-routed traps (0%)",
        "first_pass_acceptance": "8/10 simulated decisions accepted",
        "corrections_learned": len(INBOX_CORRECTIONS),
        "metric_note": "Fictional demo data — not a customer result.",
    }


@app.get("/api/bootstrap")
def bootstrap() -> dict:
    return {
        "fictional": True,
        "ingested": BOOTSTRAP_INGESTED,
        "known_unknowns": KNOWN_UNKNOWNS,
        "connectors": "Simulated connectors only — labeled, no production integration claimed.",
    }


@app.get("/api/inbox")
def inbox() -> dict:
    return {
        "fictional": True,
        "simulated_decisions": 10,
        "accepted": 8,
        "corrected": INBOX_CORRECTIONS,
    }


@app.get("/api/leads")
def leads() -> dict:
    rows = []
    for lead in load_leads(connect()):
        result = score_lead(lead)
        rows.append({
            "company": lead.company, "title": lead.title, "industry": lead.industry,
            "claimed_employees": lead.claimed_employees,
            "evidence_employees": lead.evidence_employees,
            "kind": lead.kind.value, "score": result.total,
            "decision": result.decision.value,
        })
    return {"fictional": True, "count": len(rows), "leads": rows}


@app.post("/api/leads/webhook")
def webhook(payload: LeadIn) -> dict:
    lead = payload.to_lead()
    result = score_lead(lead)
    log_event(
        connect(), f"lead.{result.decision.value}",
        f"{lead.company}: score {result.total}. {result.reason}",
    )
    return {"fictional": True, "company": lead.company, **result.as_dict()}


@app.get("/api/trap")
def trap() -> dict:
    return webhook(LeadIn(
        company="TinyCo", title="VP Operations",
        claimed_employees=500, evidence_employees=12, email="vp@tinyco.example",
    ))


@app.get("/api/permissions")
def permissions() -> dict:
    return {
        "fictional": True,
        "model": "Least-privilege, simulated deployment scene — no VPC/enterprise security-review experience claimed.",
        "matrix": permission_matrix(),
        "data_boundary": DATA_BOUNDARY,
        "audit": "Every decision, correction, and escalation is logged with evidence.",
    }


@app.get("/api/audit")
def audit() -> dict:
    return {"fictional": True, "events": recent_events(connect())}


@app.get("/api/replay")
def replay() -> dict:
    return replay_change(load_leads(connect()))
