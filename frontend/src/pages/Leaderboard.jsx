import { useEffect, useState } from 'react'
import api from '../services/api'
import { Award, Flame, Trophy } from 'lucide-react'

export default function Leaderboard() {
  const [profile, setProfile] = useState(null)
  const [badges, setBadges] = useState([])
  const [leaders, setLeaders] = useState([])

  useEffect(() => {
    Promise.all([
      api.get('/gamification/profile'),
      api.get('/gamification/badges'),
      api.get('/gamification/leaderboard'),
    ]).then(([p, b, l]) => {
      setProfile(p.data)
      setBadges(b.data)
      setLeaders(l.data.items || [])
    }).catch(() => {})
  }, [])

  return (
    <div>
      <div className="animate-fadeInUp" style={{ marginBottom: 28 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
          <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(245,158,11,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Trophy size={20} color="#fbbf24" />
          </div>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 24, fontWeight: 700, color: 'var(--text-primary)' }}>
            Achievements & Leaderboard
          </h1>
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>Earn XP and unlock badges by analyzing code, asking questions, and completing challenges.</p>
      </div>

      {profile && (
        <div className="glass-card" style={{ padding: 24, marginBottom: 24, display: 'flex', gap: 24, flexWrap: 'wrap', alignItems: 'center' }}>
          <div>
            <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>Level</div>
            <div style={{ fontSize: 28, fontWeight: 800, color: '#818cf8' }}>Lv. {profile.level}</div>
          </div>
          <div>
            <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>Total XP</div>
            <div style={{ fontSize: 28, fontWeight: 800, color: '#10b981' }}>{profile.total_xp} XP</div>
          </div>
          <div>
            <div style={{ fontSize: 12, color: 'var(--text-muted)' }}>Streak</div>
            <div style={{ fontSize: 28, fontWeight: 800, color: '#f59e0b', display: 'flex', alignItems: 'center', gap: 6 }}>
              <Flame size={22} /> {profile.streak}
            </div>
          </div>
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>
        <div className="glass-card" style={{ padding: 24 }}>
          <h3 style={{ fontSize: 16, fontWeight: 700, color: 'var(--text-primary)', marginBottom: 16, display: 'flex', alignItems: 'center', gap: 8 }}>
            <Award size={18} color="#818cf8" /> Badges
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {badges.map((b) => (
              <div key={b.key} style={{ padding: 12, borderRadius: 10, background: 'var(--bg-glass)', border: `1px solid ${b.unlocked ? 'rgba(16,185,129,0.4)' : 'var(--border-subtle)'}`, opacity: b.unlocked ? 1 : 0.55 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ fontWeight: 600, fontSize: 14, color: 'var(--text-primary)' }}>{b.name}</span>
                  <span className={`badge ${b.unlocked ? 'badge-success' : 'badge-primary'}`}>{b.unlocked ? 'Unlocked' : 'Locked'}</span>
                </div>
                <p style={{ fontSize: 12, color: 'var(--text-secondary)', marginTop: 4 }}>{b.description}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="glass-card" style={{ padding: 24 }}>
          <h3 style={{ fontSize: 16, fontWeight: 700, color: 'var(--text-primary)', marginBottom: 16 }}>Top Learners</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {leaders.map((u) => (
              <div key={u.user_id} style={{ padding: '10px 14px', borderRadius: 10, background: 'var(--bg-glass)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                  <span style={{ fontWeight: 800, color: '#818cf8', width: 24 }}>#{u.rank}</span>
                  <div>
                    <div style={{ fontWeight: 600, fontSize: 14, color: 'var(--text-primary)' }}>{u.name}</div>
                    <div style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'capitalize' }}>{u.role} · Lv. {u.level}</div>
                  </div>
                </div>
                <span className="badge badge-success">{u.total_xp} XP</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
