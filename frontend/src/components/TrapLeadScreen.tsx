import type { LeadDecision } from '../types'
import EvidenceList from './EvidenceList'
import { Badge } from './UI'

export default function TrapLeadScreen({ trap }: { trap: LeadDecision }) {
  return <>
    <p className="intro">Fixed example · A valid form can still contradict observed evidence.</p>
    <article className="panel">
      <div className="line"><h2>{trap.company} · Score {trap.score}</h2><Badge state={trap.decision}/></div>
      <p className="message caution">{trap.reason}</p>
      <EvidenceList lead={trap}/>
    </article>
    <p>Submit {trap.company} in Live lead to create a review. The AE can reject a contradictory lead. Approval and delivery are blocked.</p>
  </>
}
