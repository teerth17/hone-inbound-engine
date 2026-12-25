import type { Outcome } from '../types'
import { Heading, Icon } from './UI'

export default function OutcomeScreen({ outcome: o }: { outcome: Outcome }) {
  const m = o.runtime
  return <>
    <p className="intro">Goal · {o.outcome}</p>
    <Heading title="Runtime activity"><span className="caption">{m.total_leads} submitted {m.total_leads === 1 ? 'lead' : 'leads'}</span></Heading>
    <div className="metrics">
      {['Qualified', 'Pending approval', 'Escalated at intake', 'CRM delivered'].map((title,i) =>
        <div className="panel metric" key={title}>
          <span className={'tile ' + ['routed','approval','escalated','delivered'][i]}><Icon n={[5,8,4,9][i]}/></span>
          {title}<strong>{[m.qualified,m.awaiting_approval,m.traps_escalated,m.delivered][i]}</strong>
        </div>)}
    </div>
    <div className="panel strip"><Icon n={5}/><strong>Auto-routed contradictions</strong><span>{m.false_qualified_rate}</span></div>
    {!m.total_leads && <p>Submit a sample in Live lead to populate runtime activity.</p>}
    <Heading title="Historical baseline"><span className="tag">Seeded demo</span></Heading>
    <section className="panel">
      <dl className="baseline">
        {['Historical leads','Qualified','Pending approval','Escalated at intake'].map((label,i) =>
          <div key={label}><dt>{label}</dt><dd>{[o.total_leads,o.qualified,o.awaiting_approval,o.traps_escalated][i]}</dd></div>)}
      </dl>
      <div className="strip"><strong>Auto-routed contradictions</strong><span>{o.false_qualified_rate}</span></div>
      <div className="strip"><strong>First-pass acceptance</strong><span>{o.first_pass_acceptance}</span></div>
    </section>
    <p className="note">Qualification and CRM delivery are tracked separately. The auto-routed share tracks how often contradictions bypass review. Actual sales outcomes are unknown.</p>
  </>
}
