import { useEffect, useRef, useState } from 'react'
import Editor from '@monaco-editor/react'
import api from '../services/api'
import authService from '../services/authService'
import { toast } from 'react-hot-toast'
import { Users, Plus, Save, LogIn } from 'lucide-react'

export default function Collaboration() {
  const [sessions, setSessions] = useState([])
  const [active, setActive] = useState(null)
  const [title, setTitle] = useState('')
  const [joinCode, setJoinCode] = useState('')
  const [code, setCode] = useState('# Shared coding session\n')
  const wsRef = useRef(null)

  const loadSessions = () => {
    api.get('/collab/sessions').then((r) => setSessions(r.data)).catch(() => {})
  }

  useEffect(() => {
    loadSessions()
    return () => {
      if (wsRef.current) wsRef.current.close()
    }
  }, [])

  const connectWs = (sessionCode) => {
    if (wsRef.current) wsRef.current.close()
    const base = (import.meta.env.VITE_API_URL || 'http://localhost:8000').replace(/^http/, 'ws')
    const token = authService.getToken() || ''
    const ws = new WebSocket(`${base}/ws/collab/${sessionCode}?token=${encodeURIComponent(token)}`)
    ws.onmessage = (evt) => {
      setCode(evt.data)
    }
    wsRef.current = ws
  }

  const createSession = async (e) => {
    e.preventDefault()
    if (!title.trim()) return toast.error('Enter a session title')
    try {
      const res = await api.post('/collab/sessions', { title, language: 'python', code_content: code })
      setActive(res.data)
      setCode(res.data.code_content || '')
      setTitle('')
      loadSessions()
      connectWs(res.data.session_code)
      toast.success(`Session created: ${res.data.session_code}`)
    } catch {
      toast.error('Failed to create session')
    }
  }

  const openSession = async (sessionCode) => {
    try {
      const res = await api.get(`/collab/sessions/${sessionCode}`)
      setActive(res.data)
      setCode(res.data.code_content || '')
      connectWs(res.data.session_code)
    } catch {
      toast.error('Session not found')
    }
  }

  const handleCodeChange = (val) => {
    const next = val || ''
    setCode(next)
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(next)
    }
  }

  const saveSession = async () => {
    if (!active) return
    await api.put(`/collab/sessions/${active.session_code}`, { code_content: code })
    toast.success('Session saved')
  }

  return (
    <div>
      <div className="animate-fadeInUp" style={{ marginBottom: 28 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
          <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(6,182,212,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Users size={20} color="#22d3ee" />
          </div>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 24, fontWeight: 700, color: 'var(--text-primary)' }}>
            Collaborative Coding
          </h1>
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>Create or join a live coding room and collaborate in real time.</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '300px 1fr', gap: 20 }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          <form onSubmit={createSession} className="glass-card" style={{ padding: 18, display: 'flex', flexDirection: 'column', gap: 10 }}>
            <label className="label">New Session</label>
            <input className="input" placeholder="Session title..." value={title} onChange={(e) => setTitle(e.target.value)} />
            <button type="submit" className="btn-primary" style={{ justifyContent: 'center' }}><Plus size={14} /> Create Room</button>
          </form>

          <div className="glass-card" style={{ padding: 18, display: 'flex', flexDirection: 'column', gap: 10 }}>
            <label className="label">Join by Code</label>
            <div style={{ display: 'flex', gap: 8 }}>
              <input className="input" placeholder="CODE" value={joinCode} onChange={(e) => setJoinCode(e.target.value)} />
              <button className="btn-secondary" onClick={() => openSession(joinCode)}><LogIn size={14} /></button>
            </div>
          </div>

          <div className="glass-card" style={{ padding: 18 }}>
            <div style={{ fontSize: 13, fontWeight: 600, marginBottom: 10, color: 'var(--text-primary)' }}>Your Sessions</div>
            {sessions.length === 0 ? (
              <p style={{ fontSize: 12, color: 'var(--text-muted)' }}>No active sessions yet.</p>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {sessions.map((s) => (
                  <button key={s.id} onClick={() => openSession(s.session_code)} className="btn-secondary" style={{ justifyContent: 'space-between', fontSize: 12 }}>
                    <span>{s.title}</span>
                    <span className="badge badge-cyan">{s.session_code}</span>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="glass-card" style={{ padding: 20 }}>
          {active ? (
            <>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                <div>
                  <span style={{ fontWeight: 700, fontSize: 16, color: 'var(--text-primary)', marginRight: 10 }}>{active.title}</span>
                  <span className="badge badge-cyan">Code: {active.session_code}</span>
                </div>
                <button className="btn-primary" onClick={saveSession}><Save size={14} /> Save</button>
              </div>
              <div style={{ height: 420, borderRadius: 10, overflow: 'hidden', border: '1px solid var(--border-subtle)' }}>
                <Editor height="100%" language={active.language || 'python'} theme="vs-dark" value={code} onChange={handleCodeChange} options={{ minimap: { enabled: false }, fontSize: 14 }} />
              </div>
            </>
          ) : (
            <div style={{ padding: 80, textAlign: 'center', color: 'var(--text-muted)' }}>
              Create or join a session to start collaborating in real time.
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
