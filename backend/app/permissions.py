"""Least-privilege permission model for the deployment scene.

This is a simulated deployment design, not a claim of VPC or enterprise
security-review experience. The point an FDE must prove: the Engine gets
the minimum access to do its job, sensitive actions need a human, and
every decision is attributable in the audit log.
"""
from __future__ import annotations

# action -> actors allowed to perform it
_POLICY: dict[str, set[str]] = {
    "read_lead_fields": {"engine", "ae", "fde"},
    "retry_delivery": {"fde"},
    "write_score": {"engine"},
    "write_audit_log": {"engine", "fde"},
    "approve_lead": {"ae"},
    "deny_lead": {"ae"},
    "send_email": {"ae"},            # the Engine can never email prospects
    "export_contacts": set(),        # nobody, in this deployment design
    "change_crm_ownership": {"ae"},
    "propose_scoring_change": {"fde"},
    "promote_scoring_change": set(),  # only via a passing replay gate
}

ACTORS = {
    "engine": "Engine service account",
    "ae": "AE (human)",
    "fde": "FDE / builder",
}


def can(actor: str, action: str) -> bool:
    return actor in _POLICY.get(action, set())


def permission_matrix() -> list[dict]:
    rows = []
    descriptions = {
        "engine": (
            "Read demo data and submit scored webhooks",
            "Send email, export contacts, change CRM ownership",
        ),
        "ae": (
            "Review runtime leads, reject contradictions",
            "Change scoring rules directly, export contacts",
        ),
        "fde": (
            "Read history and retry failed CRM deliveries",
            "Promote a change without a replay pass, approve own changes",
        ),
    }
    for actor, label in ACTORS.items():
        can_text, cannot_text = descriptions[actor]
        rows.append({"actor": label, "can": can_text, "cannot": cannot_text})
    return rows


DATA_BOUNDARY = (
    "Fictional data stays in this demo. In a real deployment, what leaves the "
    "customer boundary, retention, egress, and credential scope would be agreed "
    "in security review before go-live — the Engine holds no raw secrets and "
    "acts only through scoped, logged connectors (simulated here)."
)
