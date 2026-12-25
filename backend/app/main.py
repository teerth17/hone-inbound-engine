"""Inbound Qualification Engine — FDE proof API.

All data fictional, connectors simulated and labeled. The Engine is judged
on an outcome (qualified pipeline, false-qualified < 5%), not on tasks.
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager, closing
from typing import Annotated, Literal

from fastapi.staticfiles import StaticFiles
from fastapi import Path, Request, Header, FastAPI, Depends, HTTPException
from .security import protect, authorize, tokens
from .audit import log_event, recent_events
from .db import connect, seed, insert_lead, snapshot, deliver, records
from .models import LeadIn
from .seed_data import SEED_LEADS
from .permissions import DATA_BOUNDARY, permission_matrix
from .replay import replay_change
from .scoring import score_lead
from .seed_data import BOOTSTRAP_INGESTED, INBOX_CORRECTIONS, KNOWN_UNKNOWNS



@asynccontextmanager
async def lifespan(app):
    app.state.tokens = tokens()
    with closing(connect()) as conn:
        seed(conn)
    yield


app = FastAPI(lifespan=lifespan)
app.middleware("http")(protect)


def database():
    with closing(connect()) as conn:
        yield conn


@app.get("/api/health")
def health(db=Depends(database)):
    return {"ok": True, "fictional": True, "leads": db.execute("SELECT count(*) FROM decisions").fetchone()[0]}


def metrics(rows):
    traps = [r for r in rows if r["contradiction"]]
    bad = sum(r["decision"] == "routed" for r in traps)
    return dict(total_leads=len(rows), qualified=sum(r["state"] == "routed" for r in rows),
                traps_escalated=sum(r["decision"] == "escalated" for r in traps),
                awaiting_approval=sum(r["state"] == "approval" for r in rows),
                delivered=sum(r["delivery"] == "delivered" for r in rows),
                false_qualified_rate=f"{bad}/{len(traps)} ({bad/len(traps):.0%})" if traps else "No contradictions")


@app.get("/api/outcome")
def outcome(db=Depends(database)):
    rows = records(db)
    return {"fictional": True, "outcome": "Increase qualified pipeline, keep false-qualified below 5%",
            **metrics([r for r in rows if r["origin"] == "seed"]),
            "runtime": metrics([r for r in rows if r["origin"] == "runtime"]),
            "first_pass_acceptance": "8/10 simulated decisions accepted",
            "corrections_learned": len(INBOX_CORRECTIONS)}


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
def leads(db=Depends(database)):
    rows = records(db)
    return {"fictional": True, "count": len(rows), "leads": rows}


@app.post("/api/leads/webhook")
def webhook(request: Request, payload: LeadIn,
            idempotency_key: str = Header(pattern=r"^[A-Za-z0-9_-]{1,100}$"),
            simulation: Literal["success", "timeout", "failure"] = Header("success"),
            db=Depends(database)):
    authorize(request, "write_score")
    canonical = payload.model_dump_json() + simulation
    with db:
        db.execute("BEGIN IMMEDIATE")
        prior = db.execute("SELECT * FROM requests WHERE key=?", (idempotency_key,)).fetchone()
        if prior:
            if prior["payload"] != canonical:
                raise HTTPException(409, "Key reused for different request")
            return {"fictional": True, **records(db, prior["lead_id"])[0]}
        lead = payload.to_lead()
        pk = insert_lead(db, lead)
        snapshot(db, pk, lead, "runtime", simulation)
        db.execute("INSERT INTO requests VALUES (?,?,?)", (idempotency_key, canonical, pk))
        return {"fictional": True, **records(db, pk)[0]}


@app.post("/api/leads/{pk}/{action}")
def review(request: Request, pk: Annotated[int, Path(ge=1, le=2**63 - 1)],
           action: Literal["approve", "reject", "escalate", "retry"],
           db=Depends(database)):
    authorize(request, {"retry": "retry_delivery", "reject": "deny_lead"}.get(action, "approve_lead"))
    with db:
        db.execute("BEGIN IMMEDIATE")
        rows = records(db, pk)
        if not rows or rows[0]["origin"] != "runtime":
            raise HTTPException(404, "Runtime lead required")
        row = rows[0]
        if action == "retry":
            if row["state"] != "routed" or row["delivery"] not in ("failure", "timeout"):
                raise HTTPException(409, "No failed delivery")
            log_event(db, "crm.retry", f"#{pk} FDE")
            deliver(db, pk)
            return records(db, pk)[0]
        state = row["state"]
        if state not in ("approval", "escalated") or (
            state == "escalated" and action == "escalate"
        ) or (row["contradiction"] and action == "approve"):
            raise HTTPException(409, "Invalid review transition")
        target = {"approve": "routed", "reject": "rejected", "escalate": "escalated"}[action]
        db.execute("UPDATE decisions SET state=? WHERE lead_id=?", (target, pk))
        log_event(db, "review." + action, f"#{pk} AE {state} -> {target}")
        if target == "routed":
            deliver(db, pk)
        return records(db, pk)[0]


@app.get("/api/trap")
def trap():
    lead = next(l for l in SEED_LEADS if l.company == "TinyCo")
    return {"fictional": True, "company": lead.company, **score_lead(lead).as_dict()}


@app.get("/api/permissions")
def permissions(request: Request) -> dict:
    return {
        "fictional": True,
        "role": request.state.role,
        "model": "Least-privilege, simulated deployment scene — no VPC/enterprise security-review experience claimed.",
        "matrix": permission_matrix(),
        "data_boundary": DATA_BOUNDARY,
        "audit": "Runtime decisions and reviews reference saved evidence.",
    }


@app.get("/api/audit")
def audit(db=Depends(database)) -> dict:
    return {"fictional": True, "events": recent_events(db, 100)}


@app.get("/api/replay")
def replay() -> dict:
    return replay_change(SEED_LEADS)


if os.getenv("STATIC_DIR"):
    app.mount("/", StaticFiles(directory=os.environ["STATIC_DIR"], html=True))
