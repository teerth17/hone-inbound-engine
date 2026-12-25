"""Replay gate, least-privilege permissions, audit log."""
from app.audit import init_audit, log_event, recent_events
from app.db import connect, load_leads, seed
from app.permissions import can, permission_matrix
from app.replay import replay_change
from app.seed_data import SEED_LEADS


def test_replay_blocks_claim_trusting_v2():
    result = replay_change(SEED_LEADS)
    assert result["decision"] == "PROMOTION BLOCKED"
    assert result["regresses"] > 0
    assert "TinyCo" in result["regressed_examples"]


def test_replay_reports_fixes_and_narrower_change():
    result = replay_change(SEED_LEADS)
    assert result["fixes"] >= 1
    assert "v2.1" in result["narrower_change"]
    assert result["replay_on"] == "50 fictional past leads"


def test_engine_cannot_send_email_or_export():
    assert can("engine", "write_score") is True
    assert can("engine", "send_email") is False
    assert can("engine", "export_contacts") is False


def test_only_ae_approves_and_nobody_promotes_directly():
    assert can("ae", "approve_lead") is True
    assert can("fde", "approve_lead") is False
    assert can("fde", "propose_scoring_change") is True
    assert can("fde", "promote_scoring_change") is False


def test_permission_matrix_covers_three_actors():
    matrix = permission_matrix()
    assert len(matrix) == 3
    assert all(row["can"] and row["cannot"] for row in matrix)


def test_audit_log_records_and_returns_newest_first():
    conn = connect(":memory:")
    init_audit(conn)
    log_event(conn, "lead.routed", "Northwind: score 92")
    log_event(conn, "lead.escalated", "TinyCo: contradiction")
    events = recent_events(conn)
    assert events[0]["event"] == "lead.escalated"
    assert events[1]["event"] == "lead.routed"


def test_seed_round_trip_loads_50_leads():
    conn = connect(":memory:")
    seed(conn)
    leads = load_leads(conn)
    assert len(leads) == 50
    assert any(l.company == "TinyCo" for l in leads)
    assert len(recent_events(conn)) >= 4


def test_legacy_migration_preserves_history_without_seeding():
    conn = connect(":memory:")
    conn.execute("CREATE TABLE leads(id INTEGER PRIMARY KEY,company,title,claimed,evidence,email,kind,industry)")
    conn.execute("INSERT INTO leads VALUES (7,'Existing','VP',500,480,'a@b.example','qualified','Tech')")
    init_audit(conn)
    log_event(conn, "old", "keep")
    conn.commit()
    seed(conn)
    seed(conn)
    assert len(load_leads(conn)) == 1
    assert conn.execute("SELECT origin FROM decisions WHERE lead_id=7").fetchone()[0] == "legacy"
    assert [e["event"] for e in recent_events(conn)] == ["lead.routed", "old"]


def test_replay_blocks_contradiction_even_when_label_is_wrong():
    from dataclasses import replace
    from app.models import LeadKind
    trap = next(l for l in SEED_LEADS if l.company == "TinyCo")
    result = replay_change([replace(trap, kind=LeadKind.BORDERLINE)])
    assert result["decision"] == "PROMOTION BLOCKED"
    assert result["regresses"] == 1 and result["fixes"] == 0
