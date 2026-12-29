import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useTheme } from '../context/ThemeContext'
import api from '../services/api'
import { Settings as SettingsIcon, Sun, Moon, Shield, Cpu, CheckCircle } from 'lucide-react'

export default function Settings() {
  const { theme, toggleTheme } = useTheme()
  const [providers, setProviders] = useState(null)
  const [aiHealth, setAiHealth] = useState(null)

  useEffect(() => {
    api.get('/profile/providers').then((r) => setProviders(r.data)).catch(() => {})
    api.get('/ai/health').then((r) => setAiHealth(r.data)).catch(() => {})
  }, [])

  return (
    <div style={{ maxWidth: 800 }}>
      <div className="animate-fadeInUp" style={{ marginBottom: 28 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
          <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(99,102,241,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <SettingsIcon size={20} color="#818cf8" />
          </div>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 24, fontWeight: 700, color: 'var(--text-primary)' }}>Settings</h1>
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>Appearance, connected authentication providers, and AI engine status.</p>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
        {/* Appearance */}
        <div className="glass-card" style={{ padding: 24, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div>
            <h3 style={{ fontSize: 16, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>Interface Theme</h3>
            <p style={{ fontSize: 13, color: 'var(--text-secondary)' }}>Current theme: <strong style={{ textTransform: 'capitalize' }}>{theme}</strong></p>
          </div>
          <button className="btn-secondary" onClick={toggleTheme}>
            {theme === 'dark' ? <><Sun size={15} /> Switch to Light</> : <><Moon size={15} /> Switch to Dark</>}
          </button>
        </div>

        {/* Connected Auth Providers */}
        <div className="glass-card" style={{ padding: 24 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 14 }}>
            <Shield size={18} color="#10b981" />
            <h3 style={{ fontSize: 16, fontWeight: 600, color: 'var(--text-primary)' }}>Connected Authentication</h3>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10, fontSize: 13, color: 'var(--text-secondary)' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <CheckCircle size={14} color={providers?.email_password_enabled ? '#10b981' : 'var(--text-muted)'} />
              Email & Password: {providers?.email_password_enabled ? 'Enabled' : 'Not configured (OAuth account)'}
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <CheckCircle size={14} color={providers?.google_connected ? '#10b981' : 'var(--text-muted)'} />
              Google OAuth: {providers?.google_connected ? 'Connected' : 'Not connected'}
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <CheckCircle size={14} color={providers?.github_connected ? '#10b981' : 'var(--text-muted)'} />
              GitHub OAuth: {providers?.github_connected ? 'Connected' : 'Not connected'}
            </div>
          </div>
          <div style={{ marginTop: 16 }}>
            <Link to="/profile" className="btn-secondary" style={{ fontSize: 13 }}>Manage Profile & Password</Link>
          </div>
        </div>

        {/* AI Orchestration Status */}
        <div className="glass-card" style={{ padding: 24 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 14 }}>
            <Cpu size={18} color="#818cf8" />
            <h3 style={{ fontSize: 16, fontWeight: 600, color: 'var(--text-primary)' }}>AI Provider Status</h3>
          </div>
          {aiHealth ? (
            <div style={{ fontSize: 13, color: 'var(--text-secondary)', display: 'flex', flexDirection: 'column', gap: 10 }}>
              <div>Preferred Provider: <span className="badge badge-primary">{aiHealth.preferred_provider}</span></div>
              <div>Fallback Available: {aiHealth.fallback_available ? 'Yes' : 'No'}</div>
              <div>Configured Providers: {aiHealth.configured_providers?.length ? aiHealth.configured_providers.join(', ') : 'None configured'}</div>
              {aiHealth.providers && (
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))', gap: 8, marginTop: 6 }}>
                  {Object.entries(aiHealth.providers).map(([name, info]) => (
                    <div key={name} style={{ padding: 10, borderRadius: 8, background: 'var(--bg-glass)', border: '1px solid var(--border-subtle)' }}>
                      <div style={{ fontWeight: 600, textTransform: 'capitalize', color: 'var(--text-primary)' }}>{name}</div>
                      <div style={{ fontSize: 11, color: 'var(--text-muted)' }}>Model: {info.model || 'N/A'}</div>
                      <div style={{ fontSize: 11, color: info.status === 'operational' ? '#10b981' : 'var(--text-secondary)' }}>
                        Status: {info.status}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : (
            <p style={{ fontSize: 13, color: 'var(--text-muted)' }}>Loading AI status...</p>
          )}
        </div>
      </div>
    </div>
  )
}
