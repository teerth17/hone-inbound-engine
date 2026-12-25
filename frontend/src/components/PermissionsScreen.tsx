import type { Permissions } from '../types'

export default function PermissionsScreen({ permissions: p }: { permissions: Permissions }) {
  return (
    <section>
      <h2>Permissions &amp; audit</h2>
      <p>{p.model}</p>
      <table>
        <thead><tr><th>Actor</th><th>Can</th><th>Cannot</th></tr></thead>
        <tbody>
          {p.matrix.map((m) => (
            <tr key={m.actor}><td>{m.actor}</td><td>{m.can}</td><td>{m.cannot}</td></tr>
          ))}
        </tbody>
      </table>
      <p className="note">{p.data_boundary} Every decision, correction, and escalation is audit-logged with evidence.</p>
    </section>
  )
}
