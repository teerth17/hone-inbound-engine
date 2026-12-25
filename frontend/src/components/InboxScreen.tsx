import { RecordCard } from './LiveLeadScreen'
import { Heading } from './UI'
import type { Inbox, RecordRow, Run } from '../types'

export default function InboxScreen({ inbox, rows, run }: { inbox: Inbox, rows: RecordRow[], run: Run }) {
  return <>
    <p className="intro">AE review required. Decisions preserve the original evidence and score.</p>
    <Heading title="Review queue"><span className="caption">{rows.length} open</span></Heading>
    {!rows.length && <div className="empty">No pending reviews. New borderline and escalated leads appear here.</div>}
    {rows.map(row => <RecordCard key={row.id} row={row}>
      <div className="controls actions">
        {row.contradiction ? <strong className="warning">Contradiction · Approval blocked</strong> :
          <button className="primary" onClick={() => run(`leads/${row.id}/approve`, {})}>Approve</button>}
        {row.state === 'approval' && <button onClick={() => run(`leads/${row.id}/escalate`, {})}>Escalate</button>}
        <button className="reject" onClick={() => run(`leads/${row.id}/reject`, {})}>Reject</button>
      </div>
    </RecordCard>)}
    <Heading title="Historical corrections"><span className="tag">Seeded demo</span></Heading>
    <p>{inbox.simulated_decisions} simulated decisions · {inbox.accepted} accepted · {inbox.corrected.length} corrected</p>
    <div className="duo">{inbox.corrected.map(c => <article className="panel" key={c.lead}>
      <h3>{c.lead}</h3><p>Engine · {c.engine}<br/>AE · {c.human}</p><strong>{c.learned}</strong>
    </article>)}</div>
    <p className="note">Historical examples illustrate feedback. Scoring rules stay fixed.</p>
  </>
}
