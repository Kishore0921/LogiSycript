import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import { Bell, Check } from 'lucide-react'

export default function NotificationBell() {
  const [open, setOpen] = useState(false)
  const [data, setData] = useState({ unread_count: 0, items: [] })

  const fetchNotifications = () => {
    api.get('/notifications')
      .then((res) => setData(res.data))
      .catch(() => {})
  }

  useEffect(() => {
    fetchNotifications()
  }, [])

  const markAllRead = async () => {
    await api.put('/notifications/read-all').catch(() => {})
    fetchNotifications()
  }

  return (
    <div style={{ position: 'relative' }}>
      <button className="btn-icon" onClick={() => setOpen(!open)} title="Notifications" style={{ position: 'relative' }}>
        <Bell size={16} />
        {data.unread_count > 0 && (
          <span style={{
            position: 'absolute', top: -2, right: -2, minWidth: 16, height: 16,
            borderRadius: 999, background: '#ef4444', color: '#fff', fontSize: 10,
            fontWeight: 700, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '0 4px',
          }}>
            {data.unread_count}
          </span>
        )}
      </button>

      {open && (
        <div className="glass-card" style={{
          position: 'absolute', right: 0, top: 44, width: 320, maxHeight: 380, overflowY: 'auto',
          padding: 14, zIndex: 120, boxShadow: '0 12px 32px rgba(0,0,0,0.35)',
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
            <span style={{ fontSize: 13, fontWeight: 700, color: 'var(--text-primary)' }}>Notifications</span>
            {data.unread_count > 0 && (
              <button onClick={markAllRead} style={{ background: 'none', border: 'none', color: '#818cf8', fontSize: 11, cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 4 }}>
                <Check size={12} /> Mark all read
              </button>
            )}
          </div>
          {data.items.length === 0 ? (
            <p style={{ fontSize: 12, color: 'var(--text-muted)', textAlign: 'center', padding: '20px 0' }}>No notifications</p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {data.items.map((n) => (
                <div key={n.id} style={{ padding: 10, borderRadius: 8, background: n.is_read ? 'transparent' : 'rgba(99,102,241,0.08)', border: '1px solid var(--border-subtle)' }}>
                  <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-primary)' }}>{n.title}</div>
                  <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 2 }}>{n.message}</div>
                  {n.link && (
                    <Link to={n.link} onClick={() => setOpen(false)} style={{ fontSize: 11, color: '#818cf8', display: 'inline-block', marginTop: 4 }}>
                      Open →
                    </Link>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
