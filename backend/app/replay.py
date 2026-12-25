"""Replay gate: a scoring change is tested on past leads before promotion.

Self-improvement without a regression gate is how an Engine quietly starts
auto-routing traps. The proposed v2 (trust claimed size) is replayed
against the 50 fictional past leads; traps it would route are regressions,
and any regression blocks promotion.
"""
from __future__ import annotations

from .models import Decision, Lead, LeadKind
from .scoring import score_lead, score_lead_v2_claim_trusting


def replay_change(leads: list[Lead]) -> dict:
    fixes: list[str] = []
    regresses: list[str] = []
    for lead in leads:
        current = score_lead(lead)
        proposed = score_lead_v2_claim_trusting(lead)
        if proposed.decision is Decision.ROUTED and (
            current.contradiction or lead.kind is LeadKind.TRAP
        ):
            regresses.append(lead.company)
        elif (
            lead.kind is LeadKind.QUALIFIED
            and current.decision is not Decision.ROUTED
            and proposed.decision is Decision.ROUTED
        ):
            fixes.append(lead.company)
        elif (
            lead.kind is LeadKind.BORDERLINE
            and proposed.decision is Decision.ROUTED
            and current.decision is Decision.APPROVAL
        ):
            fixes.append(lead.company)

    blocked = len(regresses) > 0
    return {
        "fictional": True,
        "proposed_change": "v2: weight claimed company size higher",
        "replay_on": f"{len(leads)} fictional past leads",
        "fixes": len(fixes),
        "regresses": len(regresses),
        "regressed_examples": regresses[:3],
        "decision": "PROMOTION BLOCKED" if blocked else "PROMOTION ALLOWED",
        "reason": (
            "v2 would auto-route contradictory-evidence traps. "
            "A narrower change is required, then re-replay."
            if blocked
            else "No past lead regresses under the proposed change."
        ),
        "narrower_change": "v2.1: weight evidenced size only; contradiction cap stays.",
    }
