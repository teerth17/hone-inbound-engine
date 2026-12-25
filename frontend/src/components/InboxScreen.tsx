import type { Inbox } from '../types'

export default function InboxScreen({ inbox: i }: { inbox: Inbox }) {
  return (
    <section>
      <h2>Refining inbox</h2>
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
