import { useEffect, useState } from 'react'
import { FALLBACK, fetchEngineData } from './api'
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
  const [data, setData] = useState<EngineData>(FALLBACK)

  useEffect(() => {
    fetchEngineData((key, value) =>
      setData((d) => ({ ...d, [key]: value })),
    )
  }, [])

  return (
    <div className="wrap">
      <header>
        <div>
          <h1>Inbound Qualification Engine</h1>
          <p>FDE deployment proof · fictional customer · simulated connectors</p>
        </div>
        <span className="badge">FICTIONAL DATA</span>
      </header>
      <nav>
        {SCREENS.map((s, idx) => (
          <button key={s} className={idx === screen ? 'on' : ''} onClick={() => setScreen(idx)}>
            {idx + 1}. {s}
          </button>
        ))}
      </nav>
      <main>
        {screen === 0 && <OutcomeScreen outcome={data.outcome} />}
        {screen === 1 && <BootstrapScreen bootstrap={data.bootstrap} />}
        {screen === 2 && <InboxScreen inbox={data.inbox} />}
        {screen === 3 && <LiveLeadScreen />}
        {screen === 4 && <TrapLeadScreen trap={data.trap} />}
        {screen === 5 && <PermissionsScreen permissions={data.permissions} />}
        {screen === 6 && <ReplayScreen replay={data.replay} />}
      </main>
      <footer>
        Built as proof-of-work for a Forward Deployed Engineering application.
        Fictional data, simulated connectors, no customer claims.
      </footer>
    </div>
  )
}
