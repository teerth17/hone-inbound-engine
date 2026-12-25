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


FORM = dict(company="Fixture", title="VP Operations", claimed_employees=500,
            evidence_employees=480, email="private@fixture.example")


def submit(key="one", simulation="success", role="engine", **changes):
    return client.post("/api/leads/webhook", json={**FORM, **changes},
                       headers={**auth[role], "Idempotency-Key": key, "Simulation": simulation})


def act(pk, action, role="ae"):
    return client.post(f"/api/leads/{pk}/{action}", headers=auth[role])


@pytest.mark.parametrize("changes", [
    {"company": " "}, {"email": "invalid"}, {"title": ""}, {"extra": True},
    {"claimed_employees": -1}, {"evidence_employees": "480"},
])
def test_invalid(changes):
    assert submit(**changes).status_code == 422
    assert client.get("/api/health").json()["leads"] == 50


def test_boundaries():
    assert client.get("/api/audit", headers={"Authorization": ""}).status_code == 401
    assert client.get("/api/health", headers={"Authorization": ""}).is_success
    assert submit(role="ae").status_code == submit(role="fde").status_code == 403
    assert act(1, "approve").status_code == 404
    assert act(999, "reject").status_code == 404
    assert client.post("/api/leads/webhook", json=FORM, headers={"Idempotency-Key": ""}).status_code == 422
    assert "access-control-allow-origin" not in client.get(
        "/api/leads", headers={"Origin": "https://outside.example"}).headers


@pytest.mark.parametrize("action", ["approve", "reject"])
def test_review(action):
    row = submit(title="Ops Manager", claimed_employees=150, evidence_employees=140).json()
    pk = row["id"]
    assert row["state"] == "approval"
    for role in ("engine", "fde"):
        assert act(pk, action, role).status_code == 403
    assert act(pk, "escalate").json()["state"] == "escalated"
    assert act(pk, "escalate").status_code == 409
    result = act(pk, action).json()
    assert result["state"] == ("routed" if action == "approve" else "rejected")
    assert result["delivery"] == ("delivered" if action == "approve" else "none")
    assert result["decision"] == "approval" and result["evidence"] == row["evidence"]
    assert act(pk, action).status_code == 409


def test_contradiction_and_replay():
    before = client.get("/api/replay").json()
    pk = submit(evidence_employees=12).json()["id"]
    assert act(pk, "approve").status_code == 409
    assert act(pk, "retry", "fde").status_code == 409
    assert act(pk, "reject").json()["state"] == "rejected"
    assert client.get("/api/replay").json() == before
    events = client.get("/api/audit").json()
    client.get("/api/trap")
    assert events == client.get("/api/audit").json()


@pytest.mark.parametrize("mode", ["timeout", "failure"])
def test_recovery(mode):
    from app.db import connect, seed
    from contextlib import closing
    row = submit(simulation=mode).json()
    pk = row["id"]
    assert row["delivery"] == mode
    with closing(connect()) as db:
        seed(db)
        assert db.execute("SELECT count(*) FROM crm").fetchone()[0] == 0
    assert act(pk, "retry").status_code == 403
    assert act(pk, "retry", "fde").json()["delivery"] == "delivered"
    assert act(pk, "retry", "fde").status_code == 409
    assert submit(simulation=mode).json()["delivery"] == "delivered"
    assert submit(company="Other").status_code == 409
    metrics = client.get("/api/outcome").json()
    assert metrics["total_leads"] == 50
    assert metrics["runtime"]["delivered"] == metrics["runtime"]["total_leads"] == 1


def test_concurrent_duplicates():
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as pool:
        ids = list(pool.map(lambda _: submit().json()["id"], range(12)))
    assert len(set(ids)) == 1
    events = client.get("/api/audit").json()["events"]
    assert sum(e["event"] == "crm.delivered" for e in events) == 1


def test_safe_logs(caplog):
    response = submit()
    cid = response.headers["x-correlation-id"]
    assert cid in caplog.text and cid in client.get("/api/audit").text
    for value in (FORM["email"], FORM["company"], auth["engine"]["Authorization"]):
        assert value not in caplog.text


def test_atomic_rollback():
    from app.db import connect
    from contextlib import closing
    import sqlite3
    with closing(connect()) as db:
        db.execute("CREATE TRIGGER fail BEFORE INSERT ON crm BEGIN SELECT RAISE(ABORT,'fail'); END")
    with pytest.raises(sqlite3.IntegrityError):
        submit()
    assert client.get("/api/health").json()["leads"] == 50
    assert "Fixture" not in client.get("/api/audit").text


def test_review_id_bounds():
    assert act(2**63, "approve").status_code == 422
    assert act(0, "reject").status_code == 422


@pytest.mark.parametrize("credential", ["", "Bearer invalid", "Basic invalid"])
def test_auth_required_for_each_data_route(credential):
    headers = {"Authorization": credential}
    for path in ("leads", "audit", "bootstrap", "inbox", "trap", "permissions", "outcome", "replay"):
        assert client.get("/api/" + path, headers=headers).status_code == 401
    for path in ("webhook", "51/approve", "51/reject", "51/escalate", "51/retry"):
        assert client.post("/api/leads/" + path, headers=headers, json=FORM).status_code == 401
    assert client.get("/api/health").json()["leads"] == 50


@pytest.mark.parametrize("action,allowed", [
    ("approve", "ae"), ("reject", "ae"), ("escalate", "ae"), ("retry", "fde")
])
def test_action_permissions(action, allowed):
    row = (submit(simulation="timeout") if action == "retry" else
           submit(title="Ops Manager", claimed_employees=150, evidence_employees=140)).json()
    for role in auth.keys() - {allowed}:
        assert act(row["id"], action, role).status_code == 403
    assert act(row["id"], action, allowed).status_code == 200


@pytest.mark.parametrize("action,role", [("approve", "ae"), ("retry", "fde")])
def test_parallel_delivery_and_audit(action, role):
    from concurrent.futures import ThreadPoolExecutor
    original = (submit(simulation="timeout") if action == "retry" else
                submit(title="Ops Manager", claimed_employees=150, evidence_employees=140)).json()
    with ThreadPoolExecutor(6) as pool:
        codes = list(pool.map(lambda _: act(original["id"], action, role).status_code, range(8)))
    assert sorted(codes) == [200] + [409] * 7
    events = client.get("/api/audit").json()["events"]
    assert [e["event"] for e in events[:3]] == (
        ["crm.delivered", "crm.retry", "crm.timeout"] if action == "retry" else
        ["crm.delivered", "review.approve", "lead.approval"])
    assert sum(e["event"] == "crm.delivered" for e in events) == 1
    saved = client.get("/api/leads").json()["leads"][0]
    for field in ("score", "evidence", "breakdown", "decision", "reason"):
        assert saved[field] == original[field]
    outcome = client.get("/api/outcome").json()
    assert outcome["qualified"] == 18 and outcome["total_leads"] == 50
    assert outcome["runtime"]["delivered"] == 1


def test_concurrent_key_conflict():
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda name: submit(company=name), ["A", "B"]))
    assert sorted(r.status_code for r in results) == [200, 409]
    assert client.get("/api/outcome").json()["runtime"]["delivered"] == 1
