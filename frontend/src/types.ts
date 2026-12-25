/** API shapes for the Inbound Qualification Engine proof (all fictional). */

export interface Metrics {
  delivered: number

  total_leads: number
  qualified: number
  traps_escalated: number
  awaiting_approval: number
  false_qualified_rate: string
}
export interface Outcome extends Metrics {
  outcome: string
  runtime: Metrics
  first_pass_acceptance: string
  corrections_learned: number
}

export interface Bootstrap {
  ingested: string[]
  known_unknowns: string[]
  connectors: string
}

export interface Correction {
  lead: string
  engine: string
  human: string
  learned: string
}

export interface Inbox {
  simulated_decisions: number
  accepted: number
  corrected: Correction[]
}

export interface Citation {
  source: string
  claim: string
  supports_conclusion: boolean
}

export interface LeadDecision {
  company: string
  score: number
  contradiction: boolean
  decision: 'routed' | 'approval' | 'escalated' | 'rejected'
  reason: string
  evidence: Citation[] | string[]
  breakdown?: { size_points: number; title_points: number; consistency_points: number }
}

export interface PermissionRow {
  actor: string
  can: string
  cannot: string
}

export interface Permissions {
  role: string
  model: string
  matrix: PermissionRow[]
  data_boundary: string
}

export interface Replay {
  proposed_change: string
  replay_on: string
  fixes: number
  regresses: number
  regressed_examples: string[]
  decision: string
  reason: string
  narrower_change: string
}

export interface EngineData {
  leads: { leads: RecordRow[] }
  audit: { events: { id:number, ts:string, event:string, detail:string }[] }
  outcome: Outcome
  bootstrap: Bootstrap
  inbox: Inbox
  trap: LeadDecision
  permissions: Permissions
  replay: Replay
}

export interface RecordRow extends LeadDecision {
  id: number
  origin: string
  state: string
  delivery: string
}
export type Run = (path?: string, body?: object, key?: string, simulation?: string) => void
