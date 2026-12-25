"""Evidence handling: citations, contradiction detection, consistency.

Core idea (the EvidenceTrace failure mode in this domain): a form can be
perfectly valid while the conclusion drawn from it is wrong. A citation
only counts if it actually supports the conclusion.
"""
from __future__ import annotations

from .models import Citation, Lead

# Below this evidence/claim ratio, the claim is treated as contradicted.
CONTRADICTION_RATIO = 0.2
# A tiny claim cannot "contradict" in a meaningful way; require a real claim.
MIN_CLAIM_FOR_CONTRADICTION = 100


def is_contradiction(lead: Lead) -> bool:
    """True when evidence flatly contradicts a material size claim."""
    return (
        lead.claimed_employees >= MIN_CLAIM_FOR_CONTRADICTION
        and lead.evidence_ratio < CONTRADICTION_RATIO
    )


def consistency_points(lead: Lead) -> int:
    """0-15 points for claim/evidence agreement. Contradiction earns zero."""
    if is_contradiction(lead):
        return 0
    ratio = lead.evidence_ratio
    if ratio >= 0.85:
        return 15
    if ratio >= 0.6:
        return 10
    if ratio >= 0.4:
        return 5
    return 2


def build_citations(lead: Lead) -> list[Citation]:
    """Citations that travel with the decision so a human can audit it."""
    contradiction = is_contradiction(lead)
    return [
        Citation(
            source="Simulated web form (fictional)",
            claim=f"{lead.title} at {lead.company}, {lead.claimed_employees} employees claimed",
            supports_conclusion=not contradiction,
        ),
        Citation(
            source="Simulated enrichment evidence (fictional)",
            claim=f"{lead.evidence_employees} employees observed for {lead.company}",
            supports_conclusion=True,
        ),
        Citation(
            source="Consistency check",
            claim=(
                f"Evidence is {lead.evidence_ratio:.0%} of claim — "
                + ("contradiction, conclusion not supported" if contradiction else "claim broadly supported")
            ),
            supports_conclusion=not contradiction,
        ),
    ]
