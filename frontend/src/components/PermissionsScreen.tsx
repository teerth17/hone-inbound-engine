import type { EngineData, Permissions } from '../types'
import { Heading } from './UI'

export default function PermissionsScreen({ permissions: p, events }: {
  permissions: Permissions, events: EngineData['audit']['events']
}) {
  return <>
    <p className="intro">{p.model}</p>
    <section className="panel matrix">
      <table><thead><tr><th>Role</th><th>Allowed</th><th>Restricted</th></tr></thead>
        <tbody>{p.matrix.map(m => <tr key={m.actor}>
          <th scope="row">{m.actor}</th><td data-label="Allowed">{m.can}</td><td data-label="Restricted">{m.cannot}</td>
        </tr>)}</tbody>
      </table>
    </section>
    <p className="note">{p.data_boundary}</p>
    <Heading title="Audit history"><span className="caption">Latest {events.length} events · UTC</span></Heading>
    <section className="panel log">
      {!events.length && <p>No audit events recorded.</p>}
      {events.map(e => <article key={e.id}>
        <time dateTime={e.ts}>{e.ts.slice(0,19).replace('T',' ')}</time>
        <code>{e.event}</code><div>{e.detail}</div>
      </article>)}
    </section>
  </>
}
