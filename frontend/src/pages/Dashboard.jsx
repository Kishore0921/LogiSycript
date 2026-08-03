import { useState, useEffect } from 'react'
import api from '../services/api'
import { useAuth } from '../context/AuthContext'
import { LayoutDashboard, MessageSquare, Code2, Target, Flame, TrendingUp, Activity, Award, Clock } from 'lucide-react'
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Legend
} from 'recharts'

const COLORS = ['#6366f1', '#8b5cf6', '#06b6d4', '#10b981', '#f59e0b', '#ef4444']

function StatCard({ icon: Icon, label, value, color = '#6366f1', delay = 0 }) {
  return (
    <div className="glass-card animate-fadeInUp" style={{ padding: 24, animationDelay: `${delay}s`, opacity: 0 }}>
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
        <div>
          <p style={{ color: 'var(--text-muted)', fontSize: 12, textTransform: 'uppercase', letterSpacing: '0.8px', marginBottom: 8 }}>{label}</p>
          <div style={{ fontFamily: 'var(--font-display)', fontSize: 32, fontWeight: 700, color: 'var(--text-primary)' }}>{value}</div>
        </div>
        <div style={{ width: 44, height: 44, borderRadius: 11, background: `${color}20`, border: `1px solid ${color}30`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <Icon size={20} color={color} />
        </div>
      </div>
    </div>
  )
}

function ScoreGauge({ score }) {
  const color = score >= 80 ? '#10b981' : score >= 60 ? '#6366f1' : score >= 40 ? '#f59e0b' : '#ef4444'
  return (
    <div style={{ textAlign: 'center' }}>
      <div style={{ position: 'relative', width: 100, height: 100, margin: '0 auto' }}>
        <svg viewBox="0 0 100 100" style={{ transform: 'rotate(-90deg)' }}>
          <circle cx="50" cy="50" r="40" fill="none" stroke="var(--border-subtle)" strokeWidth="8" />
          <circle cx="50" cy="50" r="40" fill="none" stroke={color} strokeWidth="8"
            strokeDasharray={`${(score / 100) * 251} 251`}
            strokeLinecap="round" style={{ transition: 'stroke-dasharray 1s ease' }} />
        </svg>
        <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'var(--font-display)', fontSize: 20, fontWeight: 700, color }}>
          {Math.round(score)}
        </div>
      </div>
      <div style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 6 }}>Avg Score</div>
    </div>
  )
}

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div className="glass-card" style={{ padding: '10px 14px', fontSize: 13 }}>
      <p style={{ color: 'var(--text-muted)', marginBottom: 4 }}>{label}</p>
      {payload.map((p) => (
        <p key={p.name} style={{ color: p.color, fontWeight: 600 }}>{p.name}: {p.value}</p>
      ))}
    </div>
  )
}

export default function Dashboard() {
  const { user } = useAuth()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [challenges, setChallenges] = useState([])

  useEffect(() => {
    Promise.all([
      api.get('/dashboard'),
      api.get('/challenges'),
    ]).then(([dashRes, challRes]) => {
      setData(dashRes.data)
      setChallenges(challRes.data.slice(0, 3))
    }).catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: 400 }}>
      <div className="spinner" style={{ width: 40, height: 40 }} />
    </div>
  )

  const stats = data?.stats || {}
  const weekly = data?.weekly_activity || []
  const topics = data?.topic_distribution || []
  const activity = data?.recent_activity || []

  return (
    <div>
      {/* Header */}
      <div className="animate-fadeInUp" style={{ marginBottom: 28 }}>
        <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 26, fontWeight: 700, color: 'var(--text-primary)', marginBottom: 4 }}>
          Good {new Date().getHours() < 12 ? 'morning' : new Date().getHours() < 17 ? 'afternoon' : 'evening'},{' '}
          <span className="gradient-text">{user?.name?.split(' ')[0]}</span> 👋
        </h1>
        <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>Here's your learning overview</p>
      </div>

      {/* Stats Grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 16, marginBottom: 28 }}>
        <StatCard icon={MessageSquare} label="Questions Asked" value={stats.total_questions ?? 0} color="#6366f1" delay={0} />
        <StatCard icon={Code2}         label="Codes Analyzed"  value={stats.total_analyses  ?? 0} color="#06b6d4" delay={0.1} />
        <StatCard icon={Target}        label="Challenges Done" value={stats.challenges_completed ?? 0} color="#10b981" delay={0.2} />
        <StatCard icon={Flame}         label="Day Streak"      value={stats.streak ?? 0}           color="#f59e0b" delay={0.3} />
      </div>

      {/* Charts Row */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginBottom: 24 }}>

        {/* Weekly Activity */}
        <div className="glass-card animate-fadeInUp stagger-1" style={{ padding: 24 }}>
          <h3 style={{ fontFamily: 'var(--font-display)', fontWeight: 600, color: 'var(--text-primary)', marginBottom: 20, fontSize: 15 }}>
            <TrendingUp size={16} style={{ marginRight: 8, verticalAlign: 'middle', color: '#6366f1' }} />
            Weekly Activity
          </h3>
          {weekly.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={weekly}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                <XAxis dataKey="date" tick={{ fill: 'var(--text-muted)', fontSize: 11 }} />
                <YAxis tick={{ fill: 'var(--text-muted)', fontSize: 11 }} allowDecimals={false} />
                <Tooltip content={<CustomTooltip />} />
                <Line type="monotone" dataKey="questions" stroke="#6366f1" strokeWidth={2} dot={{ fill: '#6366f1', r: 3 }} name="Questions" />
                <Line type="monotone" dataKey="analyses"  stroke="#06b6d4" strokeWidth={2} dot={{ fill: '#06b6d4', r: 3 }} name="Analyses" />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <div style={{ height: 200, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', fontSize: 14 }}>
              No activity yet — start coding!
            </div>
          )}
        </div>

        {/* Score + Topic */}
        <div className="glass-card animate-fadeInUp stagger-2" style={{ padding: 24 }}>
          <h3 style={{ fontFamily: 'var(--font-display)', fontWeight: 600, color: 'var(--text-primary)', marginBottom: 20, fontSize: 15 }}>
            <Award size={16} style={{ marginRight: 8, verticalAlign: 'middle', color: '#f59e0b' }} />
            Performance
          </h3>
          <div style={{ display: 'flex', alignItems: 'center', gap: 24 }}>
            <ScoreGauge score={stats.avg_score || 0} />
            <div style={{ flex: 1 }}>
              {topics.length > 0 ? (
                <ResponsiveContainer width="100%" height={160}>
                  <PieChart>
                    <Pie data={topics} cx="50%" cy="50%" outerRadius={65} dataKey="value" nameKey="name">
                      {topics.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                    </Pie>
                    <Tooltip formatter={(v, n) => [v, n]} contentStyle={{ background: '#161820', border: '1px solid var(--border-glass)', borderRadius: 8, fontSize: 12 }} />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <div style={{ height: 160, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', fontSize: 13, textAlign: 'center' }}>
                  Analyze some code to see topic distribution
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Row: Activity + Challenges */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>

        {/* Recent Activity */}
        <div className="glass-card animate-fadeInUp stagger-3" style={{ padding: 24 }}>
          <h3 style={{ fontFamily: 'var(--font-display)', fontWeight: 600, color: 'var(--text-primary)', marginBottom: 16, fontSize: 15 }}>
            <Activity size={16} style={{ marginRight: 8, verticalAlign: 'middle', color: '#06b6d4' }} />
            Recent Activity
          </h3>
          {activity.length === 0 ? (
            <div style={{ color: 'var(--text-muted)', fontSize: 14, padding: '20px 0', textAlign: 'center' }}>
              No activity yet. Ask a question or analyze some code!
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {activity.map((a, i) => (
                <div key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: 12 }}>
                  <div style={{
                    width: 32, height: 32, borderRadius: 8, flexShrink: 0,
                    background: a.type === 'question' ? 'rgba(99,102,241,0.15)' : 'rgba(6,182,212,0.15)',
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                  }}>
                    {a.type === 'question' ? <MessageSquare size={14} color="#818cf8" /> : <Code2 size={14} color="#22d3ee" />}
                  </div>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <p style={{ fontSize: 13, color: 'var(--text-primary)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      {a.description}
                    </p>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 2 }}>
                      <Clock size={11} color="var(--text-muted)" />
                      <span style={{ fontSize: 11, color: 'var(--text-muted)' }}>
                        {new Date(a.created_at).toLocaleDateString()}
                      </span>
                      {a.score !== null && a.score !== undefined && (
                        <span style={{ fontSize: 11, fontWeight: 600, color: a.score >= 70 ? '#10b981' : a.score >= 50 ? '#f59e0b' : '#ef4444' }}>
                          {a.score}/100
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Challenges */}
        <div className="glass-card animate-fadeInUp stagger-4" style={{ padding: 24 }}>
          <h3 style={{ fontFamily: 'var(--font-display)', fontWeight: 600, color: 'var(--text-primary)', marginBottom: 16, fontSize: 15 }}>
            <Target size={16} style={{ marginRight: 8, verticalAlign: 'middle', color: '#10b981' }} />
            Active Challenges
          </h3>
          {challenges.length === 0 ? (
            <div style={{ color: 'var(--text-muted)', fontSize: 14, padding: '20px 0', textAlign: 'center' }}>
              No challenges yet. Submit code in the Bug Vault to unlock challenges!
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {challenges.map((c) => (
                <div key={c.id} className="glass-card" style={{ padding: '14px 16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <p style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{c.title}</p>
                    <div style={{ display: 'flex', gap: 8, marginTop: 4 }}>
                      <span className={`badge ${c.difficulty === 'Easy' ? 'badge-success' : c.difficulty === 'Medium' ? 'badge-warning' : 'badge-danger'}`}>
                        {c.difficulty}
                      </span>
                      <span className={`badge ${c.status === 'Completed' ? 'badge-success' : 'badge-primary'}`}>
                        {c.status}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
