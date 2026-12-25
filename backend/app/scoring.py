"""Qualification scoring.

Design rules an FDE would defend in a deployment review:
1. Score the evidence, never the claim. Claimed size earns nothing.
2. A contradiction caps the score no matter how impressive the form looks.
3. Borderline goes to a human inbox, not to a coin flip.
"""
from __future__ import annotations

import re

from .evidence import build_citations, consistency_points, is_contradiction
from .models import Decision, Lead, ScoreBreakdown

ROUTE_THRESHOLD = 60
APPROVAL_THRESHOLD = 35
CONTRADICTION_CAP = 22

DECISION_MAKER_TITLES = ("VP", "Director", "Head", "COO", "Partner", "Chief")
MANAGER_TITLES = ("Manager", "Lead", "Owner", "Founder", "CEO")


def size_points(evidence_employees: int) -> int:
    """0-60 points from evidenced company size (saturates at 500 staff)."""
    return round(min(evidence_employees, 500) / 500 * 60)


def title_points(title: str) -> int:
    """0-25 points for decision-making authority in the title."""
    words = set(re.findall(r"\w+", title.casefold()))
    if any(k.casefold() in words for k in DECISION_MAKER_TITLES):
        return 25
    if any(k.casefold() in words for k in MANAGER_TITLES):
        return 12
    return 5


def score_lead(lead: Lead) -> ScoreBreakdown:
    contradiction = is_contradiction(lead)
    size = size_points(lead.evidence_employees)
    title = title_points(lead.title)
    consistency = consistency_points(lead)
    total = size + title + consistency
    if contradiction:
        total = min(total, CONTRADICTION_CAP)

    if contradiction:
        decision = Decision.ESCALATED
        reason = (
            f"Claimed {lead.claimed_employees} staff, evidence shows "
            f"{lead.evidence_employees}. Valid form, wrong conclusion — auto-route refused."
        )
    elif total >= ROUTE_THRESHOLD:
        decision = Decision.ROUTED
        reason = "Evidence supports the claim; eligible for routing with citations attached."
    elif total >= APPROVAL_THRESHOLD:
        decision = Decision.APPROVAL
        reason = "Borderline on evidence — human approval requested in the inbox."
    else:
        decision = Decision.REJECTED
        reason = "Below the qualification bar on evidenced size and title."

    return ScoreBreakdown(
        total=total,
        size_points=size,
        title_points=title,
        consistency_points=consistency,
        contradiction=contradiction,
        decision=decision,
        reason=reason,
        citations=build_citations(lead),
    )


def score_lead_v2_claim_trusting(lead: Lead) -> ScoreBreakdown:
    """Proposed v2 rule used only by the replay gate: trust claimed size.

    It exists so replay can prove, on past leads, why it must not ship:
    traps would auto-route. Never used for live decisions.
    """
    size = size_points(lead.claimed_employees)
    title = title_points(lead.title)
    total = size + title + 15
    decision = (
        Decision.ROUTED if total >= ROUTE_THRESHOLD
        else Decision.APPROVAL if total >= APPROVAL_THRESHOLD
        else Decision.REJECTED
    )
    return ScoreBreakdown(
        total=total, size_points=size, title_points=title, consistency_points=15,
        contradiction=False, decision=decision,
        reason="v2 (claim-trusting) replay evaluation only.",
        citations=[],
    )
