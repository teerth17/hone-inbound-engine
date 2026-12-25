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
import { Icon } from './components/UI'

const screens = ['Outcome', 'Bootstrapping', 'Refining inbox', 'Live lead',
  'Trap lead', 'Permissions & audit', 'Replay gate']
const roles: Record<string, string> = {engine: 'Engine', ae: 'AE', fde: 'FDE'}

export default function App() {
  const initial = Number(new URLSearchParams(location.search).get('s'))
  const [screen, setScreen] = useState(screens[initial] ? initial : 0)
  const [data, setData] = useState<EngineData>()
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [warning, setWarning] = useState(false)
  const [busy, setBusy] = useState(false)
  const [token, setToken] = useState('')
  const [switching, setSwitching] = useState(false)
  const [eventKey, newKey] = useState(() => crypto.randomUUID())
  const [simulation, setSimulation] = useState('success')

  async function run(path?: string, body?: object, key?: string, mode?: string, credential = token) {
    setBusy(true)
    setWarning(false)
    setError('')
    setNotice('')
    try {
      const {data: next, result} = await refresh(credential, path, body, key, mode)
      setToken(credential)
      setData(next)
      setSwitching(false)
      if (result) {
        setWarning(['timeout','failure'].includes(result.delivery) || result.contradiction)
        setNotice(`#${result.id} · ${result.company} · ${result.state} · CRM: ${result.delivery}`)
      } else if (credential === token) setNotice('Workspace refreshed.')
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Connection failed.')
    } finally {
      setBusy(false)
      window.scrollTo(0, 0)
    }
  }

  const rows = data?.leads.leads.filter(r => r.origin === 'runtime') ?? []
  const queue = rows.filter(r => ['approval','escalated'].includes(r.state))
  const role = data?.permissions.role ?? ''
  const login = <form onSubmit={e => {
    e.preventDefault()
    const value = String(new FormData(e.currentTarget).get('credential')).trim()
    if (value) run(undefined, undefined, undefined, undefined, value)
  }}>
    <label htmlFor="credential">Local demo token</label>
    <div className="controls">
      <input autoFocus={switching} autoComplete="off" id="credential" type="password" name="credential" required
        placeholder="Paste token value" disabled={busy} />
      <button className="primary" disabled={busy}>Connect</button>
      {data && <button type="button" disabled={busy} onClick={() => { setSwitching(false); setError('') }}>Cancel</button>}
    </div>
  </form>

  return <div className="shell">
    <a className="skip" href="#workspace">Skip to workspace</a>
    <aside>
      <div className="brand"><Icon n={1}/>Inbound Engine</div>
      <nav aria-label="Workspace">
        {screens.map((name, i) => <div key={name}>
          {i === 0 && <small>Workspace</small>}
          {i === 5 && <small>Governance</small>}
          <button aria-current={i === screen ? 'page' : undefined} onClick={() => {
            setScreen(i)
            setNotice('')
            window.history.replaceState(null, '', '?s=' + i)
            window.scrollTo(0, 0)
          }}><Icon n={i}/>{name}{i === 2 && !!queue.length && <b>{queue.length}</b>}</button>
        </div>)}
      </nav>
      <div className="boundary"><small>Local environment</small>Fictional data<br/>Simulated connectors</div>
    </aside>
    <div className="canvas">
      <header>
        <div className="controls"><span className="demo">Demo mode</span><span className="context">Qualification console</span></div>
        {data && <div className="controls">
          <strong>{roles[role]}</strong>
          <button disabled={busy} onClick={() => { setSwitching(true); setNotice(''); setError('') }}>Switch role</button>
          <button disabled={busy || switching} onClick={() => run()}><Icon n={6}/>Refresh</button>
        </div>}
      </header>
      <main id="workspace" tabIndex={-1}>
        {switching && <section className="panel">{login}</section>}
        <div role="status">{(busy || notice) && <p className={warning ? 'message caution' : 'message'}>{busy ? 'Updating workspace…' : notice}</p>}</div>
        {error && <p role="alert" className="message danger">{error} {switching && 'Current role unchanged.'}</p>}
        {!data ? <section className="panel login">
          <small>Local demo access</small><h1>Inbound qualification</h1>
          <p>Connect to review fictional leads and simulated CRM deliveries. Use a token from your local .env file.</p>
          {login}
          <dl>{['Submit lead webhooks', 'Review pending decisions', 'Recover failed deliveries'].map((task,i) =>
            <div key={task}><dt>{Object.values(roles)[i]}</dt><dd>{task}</dd></div>)}</dl>
        </section> : <fieldset disabled={busy || switching} aria-busy={busy}>
          <h1>{screens[screen]}</h1>
          {screen === 0 && <OutcomeScreen outcome={data.outcome} />}
          {screen === 1 && <BootstrapScreen bootstrap={data.bootstrap} />}
          {screen === 2 && <InboxScreen rows={queue} run={run} inbox={data.inbox} />}
          {screen === 3 && <LiveLeadScreen rows={rows} run={run} eventKey={eventKey}
            newEvent={() => newKey(crypto.randomUUID())} simulation={simulation} setSimulation={setSimulation}/>}
          {screen === 4 && <TrapLeadScreen trap={data.trap} />}
          {screen === 5 && <PermissionsScreen permissions={data.permissions} events={data.audit.events} />}
          {screen === 6 && <ReplayScreen replay={data.replay} />}
        </fieldset>}
        <footer>Independent FDE simulation · Fictional data · Simulated connectors</footer>
      </main>
    </div>
  </div>
}
