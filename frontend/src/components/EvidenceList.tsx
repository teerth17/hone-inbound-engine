import type { LeadDecision } from '../types'

export default function EvidenceList({ lead }: { lead: LeadDecision }) {
  const b = lead.breakdown
  return <>
    {b && <div className="points">Size <b>{b.size_points}</b> Title <b>{b.title_points}</b>
      Consistency <b>{b.consistency_points}</b>{lead.contradiction && <strong>Contradiction cap applied</strong>}</div>}
    <ul className="evidence">{lead.evidence.map((e,i) => <li key={i}>
      {typeof e === 'string' ? e : <>
        <strong>{e.source}</strong>
        <div>{e.claim}{!e.supports_conclusion && <div className="warning">Does not support qualification</div>}</div>
      </>}
    </li>)}</ul>
  </>
}
