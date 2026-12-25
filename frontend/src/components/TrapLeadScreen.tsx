import type { LeadDecision } from '../types'
import EvidenceList from './EvidenceList'

export default function TrapLeadScreen({ trap: t }: { trap: LeadDecision }) {
  return (
    <section>
      <h2>Trap lead: valid form, wrong conclusion</h2>
      <div className="card wide bad">
        <b>{t.company} — score {t.score} — ESCALATED, not auto-routed</b>
        <p>{t.reason}</p>
        <EvidenceList evidence={t.evidence} />
      </div>
      <p className="note">
        This is EvidenceTrace in Hone's domain: a correct-looking claim that does not
        support the conclusion gets stopped, with the trace shown to a human.
      </p>
    </section>
  )
}
