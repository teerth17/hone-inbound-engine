import { useState } from 'react'
import { refresh } from './api'
import type { EngineData } from './types'
import BootstrapScreen from './components/BootstrapScreen'
import InboxScreen from './components/InboxScreen'
import LiveLeadScreen from './components/LiveLeadScreen'
import OutcomeScreen from './components/OutcomeScreen'
import PermissionsScreen from './components/PermissionsScreen'
import ReplayScreen from './components/ReplayScreen'
import TrapLeadScreen from './components/TrapLeadScreen'

const SCREENS = [
  'Outcome', 'Bootstrapping', 'Refining inbox', 'Live lead',
  'Trap lead', 'Permissions & audit', 'Replay gate',
]

function initialScreen(): number {
  const s = Number(new URLSearchParams(location.search).get('s') || 0)
  return Math.min(SCREENS.length - 1, Math.max(0, s))
}

export default function App() {
  const [screen, setScreen] = useState(initialScreen)
  const [data, setData] = useState<EngineData>()
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [token, setToken] = useState('')
  async function run(path?: string, body?: object, key?: string, simulation?: string) {
    setBusy(true)
    setError('')
    try {
      setData(await refresh(token, path, body, key, simulation))
    } catch (e) {
      setError(String(e) + ' | Refresh to verify saved state.')
    } finally {
      setBusy(false)
    }
  }

  const rows = data?.leads.leads.filter(r => r.origin === 'runtime') ?? []

  return (
    <div className="wrap">
      <header>
        <div>
          <h1>Inbound Qualification Engine</h1>
          <p>FDE deployment proof · fictional customer · simulated connectors</p>
        </div>
        <span className="badge">FICTIONAL DATA</span>
      </header>
      <label>Local demo token <input type="password" disabled={busy} value={token}
        onChange={e => { setToken(e.target.value); setData(undefined) }} /></label>
      {data?.permissions.role}
      <button onClick={() => run()} disabled={busy}>Connect / Refresh</button>
      {error && <p role="alert">{error}</p>}
      <nav>
        {SCREENS.map((s, idx) => (
          <button key={s} className={idx === screen ? 'on' : ''} onClick={() => setScreen(idx)}>
            {idx + 1}. {s}
          </button>
        ))}
      </nav>
      <main>{!data && <p>Connect using a local demo token from .env. Engine submits leads, AE reviews them and FDE retries failed deliveries.</p>}{data && <fieldset disabled={busy}>
        {screen === 0 && <OutcomeScreen outcome={data.outcome} />}
        {screen === 1 && <BootstrapScreen bootstrap={data.bootstrap} />}
        {screen === 2 && <InboxScreen rows={rows} run={run} inbox={data.inbox} />}
        {screen === 3 && <LiveLeadScreen rows={rows} run={run} />}
        {screen === 4 && <TrapLeadScreen trap={data.trap} />}
        {screen === 5 && <>
          <PermissionsScreen permissions={data.permissions} />
          <h3>Latest 100 audit events</h3>
          {data.audit.events.map(e => <p key={e.id}>{e.ts} <b>{e.event}</b> {e.detail}</p>)}
        </>}
        {screen === 6 && <ReplayScreen replay={data.replay} />}
      </fieldset>}</main>
      <footer>
        Built as proof-of-work for a Forward Deployed Engineering application.
        Fictional data, simulated connectors, no customer claims.
      </footer>
    </div>
  )
}
