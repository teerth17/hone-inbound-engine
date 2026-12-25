import type { Replay } from '../types'

export default function ReplayScreen({ replay: r }: { replay: Replay }) {
  return (
    <section>
      <h2>Replay gate</h2>
      <p>Proposed change: <b>{r.proposed_change}</b> · replayed on {r.replay_on} before promotion.</p>
      <div className="grid">
        <div className="card"><b>{r.fixes}</b><span>past leads fixed</span></div>
        <div className="card"><b>{r.regresses}</b><span>past leads regressed</span></div>
      </div>
      <div className="card wide bad">
        <b>{r.decision}</b>
        <p>{r.reason} Regressing examples: {r.regressed_examples.join(', ')}.</p>
        <p className="learned">Narrower change: {r.narrower_change}</p>
      </div>
    </section>
  )
}
