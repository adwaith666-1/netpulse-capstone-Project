import { useEffect, useState } from 'react'
import { Activity, CircleCheck, CircleMinus, Network, RefreshCw, Server } from 'lucide-react'
import './App.css'

type Device = {
  device_id: string
  name: string
  device_type: string
  ip_address: string
  status: 'online' | 'offline'
}

type LoadState = 'loading' | 'ready' | 'error'

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [state, setState] = useState<LoadState>('loading')
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    fetch('/devices', { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error('Unable to load devices')
        return response.json() as Promise<Device[]>
      })
      .then((data) => {
        setDevices(data)
        setState('ready')
      })
      .catch(() => {
        if (!controller.signal.aborted) setState('error')
      })
    return () => controller.abort()
  }, [attempt])

  const online = devices.filter((device) => device.status === 'online').length
  const offline = devices.filter((device) => device.status === 'offline').length

  function refresh() {
    setState('loading')
    setAttempt((previous) => previous + 1)
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand"><span className="brand-icon"><Activity size={21} /></span><span>NetPulse</span></div>
        <span className="topbar-label">NETWORK OPERATIONS</span>
      </header>
      <main className="workspace">
        <div className="page-heading">
          <div><p className="eyebrow">OVERVIEW / INVENTORY</p><h1>Device inventory</h1><p className="subtitle">A current view of your network devices.</p></div>
          <button className="refresh-button" type="button" onClick={refresh} disabled={state === 'loading'} title="Refresh inventory"><RefreshCw size={16} aria-hidden="true" /> Refresh</button>
        </div>

        <section className="metrics" aria-label="Device summary">
          <div className="metric"><div className="metric-heading"><span>Total devices</span><span className="metric-icon total"><Network size={18} /></span></div><strong>{state === 'ready' ? devices.length : '—'}</strong><span className="metric-caption">In your inventory</span></div>
          <div className="metric"><div className="metric-heading"><span>Online devices</span><span className="metric-icon online"><CircleCheck size={18} /></span></div><strong>{state === 'ready' ? online : '—'}</strong><span className="metric-caption">Currently online</span></div>
          <div className="metric"><div className="metric-heading"><span>Offline devices</span><span className="metric-icon offline"><CircleMinus size={18} /></span></div><strong>{state === 'ready' ? offline : '—'}</strong><span className="metric-caption">Currently offline</span></div>
        </section>

        <section className="inventory" aria-labelledby="inventory-title">
          <div className="inventory-heading"><div><h2 id="inventory-title">All devices</h2><p>Registered network equipment</p></div>{state === 'ready' && <span className="record-count">{devices.length} {devices.length === 1 ? 'device' : 'devices'}</span>}</div>
          {state === 'loading' && <div className="state-message" role="status">Loading devices...</div>}
          {state === 'error' && <div className="state-message error" role="alert"><strong>Unable to load devices</strong><span>Check that the API is running, then try again.</span><button type="button" onClick={refresh}>Try again</button></div>}
          {state === 'ready' && devices.length === 0 && <div className="state-message"><Server size={24} aria-hidden="true" /><strong>No devices found</strong><span>Your inventory is empty.</span></div>}
          {state === 'ready' && devices.length > 0 && <div className="table-scroll"><table><thead><tr><th>Device</th><th>ID</th><th>Type</th><th>IP address</th><th>Status</th></tr></thead><tbody>{devices.map((device) => <tr key={device.device_id}><td><span className="device-name">{device.name}</span></td><td className="device-id">{device.device_id}</td><td className="device-type">{device.device_type}</td><td className="ip-address">{device.ip_address}</td><td><span className={`status ${device.status}`}><span className="status-dot" />{device.status}</span></td></tr>)}</tbody></table></div>}
        </section>
        <footer>NETPULSE <span> / </span> NETWORK INVENTORY</footer>
      </main>
    </div>
  )
}

export default App