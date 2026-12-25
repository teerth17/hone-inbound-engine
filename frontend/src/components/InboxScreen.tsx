import { RecordCard } from './LiveLeadScreen'
import type { Inbox, RecordRow, Run } from '../types'

export default function InboxScreen({ inbox: i, rows, run }: { inbox: Inbox, rows: RecordRow[], run: Run }) {
  return (
    <section>
      <h2>Refining inbox</h2>
      {rows.filter(r => ['approval','escalated'].includes(r.state)).map(row =>
        <RecordCard key={row.id} row={row}>
          {['approve','reject','escalate'].filter(a =>
            !(row.contradiction && a === 'approve') && !(row.state === 'escalated' && a === 'escalate')
          ).map(a => <button key={a} onClick={() => run(`leads/${row.id}/${a}`, {})}>{a}</button>)}
        </RecordCard>)}
      <h3>Historical examples</h3>
      <p>{i.simulated_decisions} simulated decisions · {i.accepted} accepted · {i.corrected.length} corrected by the AE before go-live.</p>
      {i.corrected.map((c) => (
        <div className="card wide" key={c.lead}>
          <b>{c.lead}</b>
          <p>Engine: {c.engine} → Human: {c.human}</p>
          <p className="learned">Learned: {c.learned}</p>
        </div>
      ))}
      <p className="note">Autonomy is dialed up only after corrections stop — preference is learned, not prompted once.</p>
    </section>
  )
}
