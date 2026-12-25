import type { Bootstrap } from '../types'

export default function BootstrapScreen({ bootstrap: b }: { bootstrap: Bootstrap }) {
  return (
    <section>
      <h2>Bootstrapping</h2>
      <p>Before live autonomy, the Engine learns the customer context — and says what it does not know.</p>
      <h3>Ingested</h3>
      <ul>{b.ingested.map((x) => <li key={x}>{x}</li>)}</ul>
      <h3>Known unknowns</h3>
      <ul>{b.known_unknowns.map((x) => <li key={x}>{x}</li>)}</ul>
      <p className="note">{b.connectors}</p>
    </section>
  )
}
