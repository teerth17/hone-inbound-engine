import { useState } from 'react'
import { sendLeadWebhook } from '../api'
import type { LeadDecision } from '../types'
import EvidenceList from './EvidenceList'

export default function LiveLeadScreen() {
  const [live, setLive] = useState<LeadDecision | null>(null)
  return (
    <section>
      <h2>Live lead webhook</h2>
      <p>A new lead arrives. Evidence is checked before routing — citations travel with the decision.</p>
      <button className="cta" onClick={async () => setLive(await sendLeadWebhook())}>
        Send fictional lead webhook
      </button>
      {live && (
        <div className="card wide good">
          <b>{live.company} — score {live.score} — {live.decision}</b>
          <p>{live.reason}</p>
          <EvidenceList evidence={live.evidence} />
        </div>
      )}
    </section>
  )
}
