"""Domain models for the Inbound Qualification Engine proof.

All customer data in this project is fictional. Connectors are simulated
and labeled as such everywhere they appear.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict


class Decision(str, Enum):
    ROUTED = "routed"          # evidence supports the claim; send to a rep
    APPROVAL = "approval"      # borderline; a human decides in the inbox
    ESCALATED = "escalated"    # claim contradicts evidence; never auto-route
    REJECTED = "rejected"      # below the qualification bar on evidence


class LeadKind(str, Enum):
    QUALIFIED = "qualified"
    BORDERLINE = "borderline"
    REJECTED = "rejected"
    TRAP = "trap"  # valid-looking form, conclusion the evidence does not support


@dataclass(frozen=True)
class Lead:
    """A fictional inbound lead: what the form claimed vs. what evidence shows."""

    company: str
    title: str
    claimed_employees: int
    evidence_employees: int
    email: str
    kind: LeadKind
    industry: str = "SaaS"
    source: str = "simulated web form"

    @property
    def evidence_ratio(self) -> float:
        """Evidence size as a fraction of claimed size (1.0 = claim fully supported)."""
        if self.claimed_employees <= 0:
            return 0.0
        return self.evidence_employees / self.claimed_employees


class LeadIn(BaseModel):
    """Webhook payload for a newly arrived (fictional) lead."""

    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True, str_max_length=160)
    company: str = Field(min_length=1)
    title: str = Field(min_length=1)
    claimed_employees: int = Field(ge=0, le=1000000000)
    evidence_employees: int = Field(ge=0, le=1000000000)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    industry: str = Field(default="SaaS", min_length=1)

    def to_lead(self) -> Lead:
        return Lead(
            company=self.company,
            title=self.title,
            claimed_employees=self.claimed_employees,
            evidence_employees=self.evidence_employees,
            email=self.email,
            kind=LeadKind.BORDERLINE,  # unknown until scored
            industry=self.industry,
            source="simulated webhook",
        )


@dataclass
class Citation:
    """One piece of evidence attached to a decision, so a human can audit it."""

    source: str
    claim: str
    supports_conclusion: bool


@dataclass
class ScoreBreakdown:
    total: int
    size_points: int
    title_points: int
    consistency_points: int
    contradiction: bool
    decision: Decision
    reason: str
    citations: list[Citation] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "score": self.total,
            "breakdown": {
                "size_points": self.size_points,
                "title_points": self.title_points,
                "consistency_points": self.consistency_points,
            },
            "contradiction": self.contradiction,
            "decision": self.decision.value,
            "reason": self.reason,
            "evidence": [
                {
                    "source": c.source,
                    "claim": c.claim,
                    "supports_conclusion": c.supports_conclusion,
                }
                for c in self.citations
            ],
        }
