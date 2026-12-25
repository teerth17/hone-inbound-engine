import type { Replay } from '../types'
import { Heading, Icon } from './UI'

export default function ReplayScreen({ replay: r }: { replay: Replay }) {
  const blocked = r.regresses > 0
  return <>
    <p className="intro">Evaluate a proposed scoring change against {r.replay_on}.</p>
    <section className="panel">
      <small>Proposed change</small><h2>{r.proposed_change}</h2>
      <div className="duo results">
        <div>Potential fixes<strong>{r.fixes}</strong></div>
        <div className={blocked ? 'danger' : ''}>Regressions<strong>{r.regresses}</strong></div>
      </div>
      <div className={'message ' + (blocked ? 'danger' : '')}>
        <h3><Icon n={blocked ? 4 : 7}/> {r.decision}</h3>{r.reason}
      </div>
      {!!r.regressed_examples.length && <>
        <Heading title="Regression examples"/>
        <div className="controls">{r.regressed_examples.map(e => <span className="tag" key={e}>{e}</span>)}</div>
      </>}
    </section>
    <Heading title="Narrower proposal"/><p>{r.narrower_change}</p>
  </>
}
