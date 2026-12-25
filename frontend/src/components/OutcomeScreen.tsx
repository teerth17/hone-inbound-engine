import type { Outcome } from '../types'

export default function OutcomeScreen({ outcome: o }: { outcome: Outcome }) {
  return (
    <section>
      <h2>Outcome, not a task</h2>
      <p className="big">{o.outcome}</p>
      {[o.runtime, o].map((m, idx) => <div key={idx}>
        <h3>{idx ? 'Seeded history' : 'Runtime simulation'}</h3>
        <div className="grid">
          <div className="card"><b>{m.qualified} / {m.total_leads}</b><span>qualified</span></div>
          <div className="card"><b>{m.traps_escalated}</b><span>contradictions escalated at intake</span></div>
          <div className="card"><b>{m.awaiting_approval}</b><span>borderline at current state</span></div>
          <div className="card"><b>{idx ? '8/10' : m.delivered}</b><span>{idx ? 'simulated first-pass acceptance' : 'CRM deliveries'}</span></div>
        </div>
        <p>Auto-routed contradictions ? {m.false_qualified_rate}</p>
      </div>)}
      <p className="note">Fictional data. True sales outcomes are unknown.</p>
    </section>
  )
}
