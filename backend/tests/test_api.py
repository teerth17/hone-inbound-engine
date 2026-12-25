"""API surface: every screen's endpoint, fictional labeling included."""
from fastapi.testclient import TestClient

from app.main import app

import pytest


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    global client
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    from secrets import token_hex
    global auth
    auth = {}
    for role in ("engine", "ae", "fde"):
        token = token_hex(16)
        monkeypatch.setenv(role.upper() + "_TOKEN", token)
        auth[role] = {"Authorization": "Bearer " + token}
    with TestClient(app, headers={**auth["engine"], "Idempotency-Key": "test"}) as client:
        yield


def test_health_reports_50_leads():
    body = client.get("/api/health").json()
    assert body["ok"] is True and body["leads"] == 50


def test_outcome_metrics_are_consistent():
    body = client.get("/api/outcome").json()
    assert body["fictional"] is True
    assert body["total_leads"] == 50
    assert body["qualified"] == 18
    assert body["traps_escalated"] == 12
    assert "0%" in body["false_qualified_rate"]


def test_bootstrap_lists_known_unknowns():
    body = client.get("/api/bootstrap").json()
    assert len(body["known_unknowns"]) == 4
    assert "Simulated" in body["connectors"]


def test_inbox_corrections():
    body = client.get("/api/inbox").json()
    assert body["accepted"] == 8
    assert len(body["corrected"]) == 2


def test_webhook_routes_supported_lead_with_citations():
    body = client.post("/api/leads/webhook", json={
        "company": "Northwind Logistics", "title": "VP Operations",
        "claimed_employees": 520, "evidence_employees": 480,
        "email": "ops@northwind.example",
    }).json()
    assert body["decision"] == "routed"
    assert len(body["evidence"]) == 3


def test_webhook_escalates_trap_and_audit_logs_it():
    body = client.post("/api/leads/webhook", json={
        "company": "TinyCo", "title": "VP Operations",
        "claimed_employees": 500, "evidence_employees": 12,
        "email": "vp@tinyco.example",
    }).json()
    assert body["decision"] == "escalated"
    events = client.get("/api/audit").json()["events"]
    assert any(e["event"] == "lead.escalated" and "TinyCo" in e["detail"] for e in events)


def test_trap_endpoint_and_replay_and_permissions():
    assert client.get("/api/trap").json()["decision"] == "escalated"
    assert client.get("/api/replay").json()["decision"] == "PROMOTION BLOCKED"
    perms = client.get("/api/permissions").json()
    assert len(perms["matrix"]) == 3
    assert "no VPC" in perms["model"]


def test_leads_endpoint_lists_all_50_with_decisions():
    body = client.get("/api/leads").json()
    assert body["count"] == 50
    assert all("decision" in row and "score" in row for row in body["leads"])


def test_concurrent_webhooks_do_not_500():
    """Regression: shared SQLite connection across threads used to 500."""
    import concurrent.futures

    def post(i):
        return client.post("/api/leads/webhook", headers={"Idempotency-Key": str(i)}, json={
            "company": f"Concurrent {i}", "title": "VP Ops",
            "claimed_employees": 300, "evidence_employees": 290,
            "email": "c@c.example",
        }).status_code

    with concurrent.futures.ThreadPoolExecutor(10) as pool:
        codes = list(pool.map(post, range(20)))
    assert codes == [200] * 20
