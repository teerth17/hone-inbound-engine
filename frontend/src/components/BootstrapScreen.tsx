import type { Bootstrap } from '../types'
import { Icon } from './UI'

export default function BootstrapScreen({ bootstrap: b }: { bootstrap: Bootstrap }) {
  return <>
    <p className="intro">Review the simulated deployment inputs and questions to resolve with the customer.</p>
    <div className="duo">{[b.ingested,b.known_unknowns].map((list,i) =>
      <section className="panel" key={i}>
        <h2>{i ? 'Known unknowns' : 'Ingested inputs'}</h2>
        <ul className="inputs">{list.map(item => <li key={item}><Icon n={i ? 8 : 7}/>{item}</li>)}</ul>
      </section>)}</div>
    <p className="message">{b.connectors}</p>
  </>
}
