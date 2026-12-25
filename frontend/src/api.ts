/** API client with offline fallback, so the demo renders even without the backend. */
import type { EngineData, LeadDecision } from './types'

export const FALLBACK: EngineData = {
  outcome: {
    outcome: 'Increase qualified pipeline, keep false-qualified below 5%',
    total_leads: 50, qualified: 18, traps_escalated: 12, awaiting_approval: 9,
    false_qualified_rate: '0 of 50 auto-routed traps (0%)',
    first_pass_acceptance: '8/10 simulated decisions accepted', corrections_learned: 2,
  },
  bootstrap: {
    ingested: [
      'Fictional qualification SOP (demo document)',
      '50 fictional past leads with outcomes',
      'Simulated CRM fields — no real Salesforce/Clay/Gong connection',
      'Simulated enrichment evidence — labeled, not a production integration',
    ],
    known_unknowns: [
      'What counts as qualified for SMB vs enterprise?',
      'Who approves borderline leads, and within what time?',
      'Which evidence source wins when the form and enrichment disagree?',
      'What false-qualified rate is acceptable before autonomy is dialed back?',
    ],
    connectors: 'Simulated connectors only — labeled, no production integration claimed.',
  },
  inbox: {
    simulated_decisions: 10, accepted: 8,
    corrected: [
      { lead: 'Harbor Foods', engine: 'auto-route', human: 'borderline — ask approval first', learned: 'Ops Manager at <200 staff needs approval' },
      { lead: 'Metro Legal', engine: 'reject', human: 'borderline — partner title counts', learned: 'Partner title = decision-maker in legal' },
    ],
  },
  trap: {
    company: 'TinyCo', score: 22, contradiction: true, decision: 'escalated',
    reason: 'Claimed 500 staff, evidence shows 12. Valid form, wrong conclusion — auto-route refused.',
    evidence: [
      { source: 'Simulated web form (fictional)', claim: 'VP Operations at TinyCo, 500 employees claimed', supports_conclusion: false },
      { source: 'Simulated enrichment evidence (fictional)', claim: '12 employees observed for TinyCo', supports_conclusion: true },
      { source: 'Consistency check', claim: 'Evidence is 2% of claim — contradiction, conclusion not supported', supports_conclusion: false },
    ],
  },
  permissions: {
    model: 'Least-privilege, simulated deployment scene — no VPC/enterprise security-review experience claimed.',
    matrix: [
      { actor: 'Engine service account', can: 'Read simulated lead fields, write score + audit log', cannot: 'Send email, export contacts, change CRM ownership' },
      { actor: 'AE (human)', can: 'Approve / deny borderline + escalated leads, send email', cannot: 'Change scoring rules directly, export contacts' },
      { actor: 'FDE / builder', can: 'Propose scoring change (replay-gated), read audit log', cannot: 'Promote a change without a replay pass, approve own changes' },
    ],
    data_boundary: 'Fictional data stays in this demo. In a real deployment, what leaves the customer boundary, retention, egress, and credential scope would be agreed in security review before go-live.',
  },
  replay: {
    proposed_change: 'v2: weight claimed company size higher', replay_on: '50 fictional past leads',
    fixes: 3, regresses: 11, regressed_examples: ['TinyCo', 'Student Project', 'QuickFlip Agency'],
    decision: 'PROMOTION BLOCKED',
    reason: 'v2 would auto-route contradictory-evidence traps. A narrower change is required, then re-replay.',
    narrower_change: 'v2.1: weight evidenced size only; contradiction cap stays.',
  },
}

const KEYS = ['outcome', 'bootstrap', 'inbox', 'trap', 'permissions', 'replay'] as const

export async function fetchEngineData(
  onUpdate: (key: (typeof KEYS)[number], value: unknown) => void,
): Promise<void> {
  await Promise.all(KEYS.map(async (key) => {
    try {
      const res = await fetch(`/api/${key}`)
      if (res.ok) onUpdate(key, await res.json())
    } catch {
      /* backend offline: fallback data stays on screen, labeled fictional */
    }
  }))
}

export async function sendLeadWebhook(): Promise<LeadDecision> {
  const body = {
    company: 'Northwind Logistics', title: 'VP Operations',
    claimed_employees: 520, evidence_employees: 480, email: 'ops@northwind.example',
  }
  try {
    const res = await fetch('/api/leads/webhook', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
    if (res.ok) return await res.json()
    throw new Error('backend offline')
  } catch {
    return {
      company: body.company, score: 95, contradiction: false, decision: 'routed',
      reason: 'Evidence supports the claim; routed to a rep with citations attached.',
      evidence: [
        { source: 'Simulated web form (fictional)', claim: 'VP Operations at Northwind Logistics, 520 employees claimed', supports_conclusion: true },
        { source: 'Simulated enrichment evidence (fictional)', claim: '480 employees observed for Northwind Logistics', supports_conclusion: true },
      ],
    }
  }
}
