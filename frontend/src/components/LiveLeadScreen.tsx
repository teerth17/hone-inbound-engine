import type { RecordRow, Run } from '../types'
import EvidenceList from './EvidenceList'
import { Badge, Heading } from './UI'

const samples = [
  ['Northwind Logistics', 'VP Operations', 520, 480],
  ['Harbor Foods', 'Ops Manager', 150, 140],
  ['TinyCo', 'VP Operations', 500, 12],
] as const

export function RecordCard({ row, children }: { row: RecordRow, children?: React.ReactNode }) {
  return <article className="panel">
    <div className="line">
      <h3><code>#{row.id}</code> {row.company}</h3>
      <div className="controls"><strong>Score {row.score}</strong>
        <Badge state={row.state}/><Badge state={row.delivery}/></div>
    </div>
    <p>Initial decision · {row.decision} — {row.reason}</p>
    <EvidenceList lead={row}/>
    {children}
  </article>
}

interface Props {
  rows: RecordRow[]
  run: Run
  eventKey: string
  newEvent: () => void
  simulation: string
  setSimulation: (mode: string) => void
}
export default function LiveLeadScreen({ rows, run, eventKey, newEvent, simulation, setSimulation }: Props) {
  return <>
    <p className="intro">Submit a fictional webhook as Engine. Each sample includes simulated enrichment.</p>
    <section className="panel">
      <div className="line">
        <div><small>Webhook event</small><code>{eventKey}</code></div>
        <button onClick={newEvent}>New event</button>
      </div>
      <p>Repeat a sample to test deduplication. Start a new event before changing inputs.</p>
      <label>Automatic CRM delivery <select value={simulation} onChange={e => setSimulation(e.target.value)}>
        <option>success</option><option>timeout</option><option>failure</option>
      </select></label>
      <div className="samples">{samples.map(([company,title,claimed_employees,evidence_employees]) =>
        <button key={company} onClick={() => run('leads/webhook', {
          company, title, claimed_employees, evidence_employees, email: 'ops@fiction.example',
        }, eventKey, simulation)}>{company}<span>{claimed_employees} claimed · {evidence_employees} observed</span></button>)}</div>
    </section>
    <Heading title="Runtime leads"><span className="caption">{rows.length} {rows.length === 1 ? 'record' : 'records'} · newest first</span></Heading>
    {!rows.length && <div className="empty">No runtime leads yet. Select a sample above to submit it.</div>}
    {rows.map(row => <RecordCard key={row.id} row={row}>
      {['failure','timeout'].includes(row.delivery) && <div className="line danger message">
        <strong>Delivery incomplete. The lead is saved.</strong>
        <button onClick={() => run(`leads/${row.id}/retry`, {})}>Retry as FDE</button>
      </div>}
    </RecordCard>)}
  </>
}
