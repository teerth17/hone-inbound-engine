import type { Outcome } from '../types'

export default function OutcomeScreen({ outcome: o }: { outcome: Outcome }) {
  return (
    <section>
      <h2>Outcome, not a task</h2>
      <p className="big">{o.outcome}</p>
      <div className="grid">
        <div className="card"><b>{o.qualified}</b><span>qualified of {o.total_leads} fictional leads</span></div>
        <div className="card"><b>{o.traps_escalated}</b><span>traps escalated to a human</span></div>
        <div className="card"><b>0%</b><span>false-qualified auto-routed</span></div>
        <div className="card"><b>8/10</b><span>first-pass acceptance</span></div>
      </div>
      <p className="note">
        {o.awaiting_approval} borderline leads wait in the approval inbox instead of being
        guessed at. Metrics are fictional demo data, not a customer result — the point is
        the Engine is judged on pipeline quality, not leads scored.
      </p>
    </section>
  )
}
