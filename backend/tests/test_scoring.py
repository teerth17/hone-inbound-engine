"""Scoring + evidence rules: score evidence, never the claim."""
from app.evidence import consistency_points, is_contradiction
from app.models import Decision, Lead, LeadKind
from app.scoring import CONTRADICTION_CAP, score_lead, size_points, title_points
from app.seed_data import SEED_LEADS


def lead(company="TestCo", title="VP Operations", claimed=500, evidence=480):
    return Lead(company, title, claimed, evidence, "x@test.example", LeadKind.BORDERLINE)


def test_seed_has_50_fictional_leads():
    assert len(SEED_LEADS) == 50
    assert all(l.email.endswith(".example") for l in SEED_LEADS)


def test_qualified_lead_routes():
    result = score_lead(lead())
    assert result.decision is Decision.ROUTED
    assert result.total >= 60


def test_trap_lead_escalates_not_routes():
    result = score_lead(lead(company="TinyCo", claimed=500, evidence=12))
    assert result.decision is Decision.ESCALATED
    assert result.contradiction is True


def test_contradiction_caps_score():
    result = score_lead(lead(claimed=5000, evidence=40))
    assert result.total <= CONTRADICTION_CAP


def test_claim_size_earns_nothing():
    small_claim = score_lead(lead(claimed=480, evidence=480))
    huge_claim = score_lead(lead(claimed=48000, evidence=480))
    assert huge_claim.size_points == small_claim.size_points


def test_borderline_goes_to_approval_inbox():
    result = score_lead(lead(title="Ops Manager", claimed=150, evidence=140))
    assert result.decision is Decision.APPROVAL


def test_small_honest_company_rejected_not_escalated():
    result = score_lead(lead(title="Owner", claimed=25, evidence=22))
    assert result.decision is Decision.REJECTED
    assert result.contradiction is False


def test_decision_maker_title_outscores_manager():
    assert title_points("VP Operations") > title_points("Ops Manager") > title_points("Intern")


def test_size_points_saturate():
    assert size_points(500) == size_points(5000) == 60
    assert size_points(0) == 0


def test_consistency_points_zero_on_contradiction():
    assert consistency_points(lead(claimed=500, evidence=12)) == 0
    assert consistency_points(lead(claimed=500, evidence=480)) == 15


def test_small_claim_cannot_contradict():
    assert is_contradiction(lead(claimed=50, evidence=5)) is False


def test_every_seed_trap_escalates_and_no_trap_routes():
    for seed in SEED_LEADS:
        result = score_lead(seed)
        if seed.kind is LeadKind.TRAP:
            assert result.decision is Decision.ESCALATED, seed.company
        if seed.kind is LeadKind.QUALIFIED:
            assert result.decision is Decision.ROUTED, seed.company


def test_citations_travel_with_decision():
    result = score_lead(lead(claimed=500, evidence=12))
    assert len(result.citations) == 3
    assert any(not c.supports_conclusion for c in result.citations)


def test_contradiction_boundary():
    assert is_contradiction(lead(claimed=100, evidence=19))
    assert not is_contradiction(lead(claimed=100, evidence=20))


def test_title_words_are_case_insensitive_and_complete():
    for title in ("COORDINATOR", "Coordinator", "Headcount Analyst", "Partnerships Analyst"):
        assert score_lead(lead(title=title, claimed=200, evidence=200)).decision is Decision.APPROVAL
    for title in ("vp sales", "VP, Sales", "coo", "Head of Ops"):
        assert score_lead(lead(title=title, claimed=200, evidence=200)).decision is Decision.ROUTED
