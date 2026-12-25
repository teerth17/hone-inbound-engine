import type { RecordRow, Run } from '../types'
import EvidenceList from './EvidenceList'

const samples = [
  ['Northwind Logistics', 'VP Operations', 520, 480],
  ['Harbor Foods', 'Ops Manager', 150, 140],
  ['TinyCo', 'VP Operations', 500, 12],
] as const

export function RecordCard({ row, children }: { row: RecordRow, children?: React.ReactNode }) {
  return <div className={'card wide ' + (row.contradiction ? 'bad' : '')}>
    <b>#{row.id} {row.company} | Score {row.score} | {row.state} | CRM {row.delivery}</b>
    <p>Initial decision ({row.decision}) ? {row.reason}</p>
    <EvidenceList evidence={row.evidence} />
    {children}
  </div>
}

export default function LiveLeadScreen({ rows, run }: { rows: RecordRow[], run: Run }) {
  return <section>
    <h2>Live lead webhook</h2>
    <p>Submit a fictional form with simulated enrichment. Review saved results below.</p>
    {samples.map(([company, title, claimed_employees, evidence_employees]) =>
      <button key={company} className="cta" onClick={() => run('leads/webhook', {
        company, title, claimed_employees, evidence_employees, email: 'ops@fiction.example',
      })}>{company}</button>)}
    {rows.map(row => <RecordCard key={row.id} row={row} />)}
  </section>
}
