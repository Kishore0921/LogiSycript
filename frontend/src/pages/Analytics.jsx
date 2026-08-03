import { useState, useEffect } from 'react'
import api from '../services/api'
import { BarChart2, TrendingUp, AlertCircle, Brain, Flame, Sparkles, ChevronRight } from 'lucide-react'
import {
  BarChart, Bar, LineChart, Line, RadarChart, Radar, PolarGrid,
  PolarAngleAxis, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, Cell, Legend
} from 'recharts'

const COLORS = ['#6366f1', '#8b5cf6', '#06b6d4', '#10b981', '#f59e0b', '#ef4444']

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null
  return (
    <div className="glass-card" style={{ padding: '10px 14px', fontSize: 12 }}>
      <p style={{ color: 'var(--text-muted)', marginBottom: 4 }}>{label}</p>
      {payload.map((p) => (
        <p key={p.name} style={{ color: p.color, fontWeight: 600 }}>{p.name}: {p.value}</p>
      ))}
    </div>
  )
}

function SectionHeader({ icon: Icon, title, color, badge }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 20 }}>
      <div style={{ width: 36, height: 36, borderRadius: 9, background: `${color}20`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <Icon size={18} color={color} />
      </div>
      <h2 style={{ fontFamily: 'var(--font-display)', fontWeight: 700, fontSize: 17, color: 'var(--text-primary)' }}>{title}</h2>
      {badge && <span className="badge badge-primary" style={{ fontSize: 10 }}>{badge}</span>}
    </div>
  )
}

export default function Analytics() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/analytics')
      .then((r) => setData(r.data))
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  if (loading) return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', height: 400 }}>
      <div className="spinner" style={{ width: 40, height: 40 }} />
    </div>
  )

  const topics = data?.topics_studied || []
  const mistakes = data?.mistake_categories || []
  const trend = data?.improvement_trend || []
  const weak = data?.weak_concepts || []
  const strong = data?.strong_concepts || []
  const recs = data?.recommendations || []
  const streak = data?.streak || 0

  // Build radar data from concepts
  const radarData = [...weak.slice(0, 3).map(c => ({ subject: c, value: 35 })),
                     ...strong.slice(0, 3).map(c => ({ subject: c, value: 85 }))]

  const isEmpty = topics.length === 0 && mistakes.length === 0 && trend.length === 0

  return (
    <div>
      {/* Header */}
      <div className="animate-fadeInUp" style={{ marginBottom: 28 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
          <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(16,185,129,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <BarChart2 size={20} color="#34d399" />
          </div>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 24, fontWeight: 700, color: 'var(--text-primary)' }}>Learning Analytics</h1>
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>
          Track your progress, identify weak spots, and get AI-powered recommendations.
        </p>
      </div>

      {/* Streak banner */}
      <div className="animate-fadeInUp stagger-1" style={{ padding: '16px 24px', background: 'linear-gradient(135deg,rgba(245,158,11,0.12),rgba(239,68,68,0.08))', border: '1px solid rgba(245,158,11,0.2)', borderRadius: 14, marginBottom: 24, display: 'flex', alignItems: 'center', gap: 14 }}>
        <div style={{ width: 44, height: 44, borderRadius: '50%', background: 'rgba(245,158,11,0.2)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <Flame size={22} color="#fbbf24" />
        </div>
        <div>
          <p style={{ fontFamily: 'var(--font-display)', fontWeight: 700, fontSize: 18, color: 'var(--text-primary)' }}>
            {streak} Day{streak !== 1 ? 's' : ''} Streak 🔥
          </p>
          <p style={{ fontSize: 13, color: 'var(--text-secondary)' }}>
            {streak > 0 ? 'Keep going! Complete challenges to extend your streak.' : 'Complete a challenge to start your streak!'}
          </p>
        </div>
      </div>

      {isEmpty ? (
        <div className="glass-card" style={{ padding: 60, textAlign: 'center' }}>
          <BarChart2 size={48} color="var(--text-muted)" style={{ marginBottom: 16 }} />
          <p style={{ fontSize: 18, fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 8 }}>No analytics yet</p>
          <p style={{ fontSize: 14, color: 'var(--text-muted)' }}>Use the Code Mentor and Bug Vault to generate learning data.</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>

          {/* Row 1: Topics + Mistakes */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>
            {/* Topics Studied */}
            <div className="glass-card animate-fadeInUp stagger-2" style={{ padding: 24 }}>
              <SectionHeader icon={Brain} title="Topics Studied" color="#6366f1" />
              {topics.length > 0 ? (
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart data={topics} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" horizontal={false} />
                    <XAxis type="number" tick={{ fill: 'var(--text-muted)', fontSize: 11 }} />
                    <YAxis dataKey="topic" type="category" width={90} tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} />
                    <Tooltip content={<CustomTooltip />} />
                    <Bar dataKey="count" name="Sessions" radius={[0, 4, 4, 0]}>
                      {topics.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <div style={{ height: 220, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', fontSize: 13 }}>
                  No topic data yet
                </div>
              )}
            </div>

            {/* Mistake Categories */}
            <div className="glass-card animate-fadeInUp stagger-3" style={{ padding: 24 }}>
              <SectionHeader icon={AlertCircle} title="Mistake Patterns" color="#ef4444" />
              {mistakes.length > 0 ? (
                <ResponsiveContainer width="100%" height={220}>
                  <BarChart data={mistakes}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                    <XAxis dataKey="category" tick={{ fill: 'var(--text-muted)', fontSize: 11 }} />
                    <YAxis tick={{ fill: 'var(--text-muted)', fontSize: 11 }} allowDecimals={false} />
                    <Tooltip content={<CustomTooltip />} />
                    <Bar dataKey="count" name="Count" radius={[4, 4, 0, 0]}>
                      {mistakes.map((_, i) => <Cell key={i} fill={['#ef4444', '#f59e0b', '#8b5cf6'][i % 3]} />)}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <div style={{ height: 220, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', fontSize: 13 }}>
                  No errors tracked yet
                </div>
              )}
            </div>
          </div>

          {/* Row 2: Trend + Radar */}
          <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 20 }}>
            {/* Improvement Trend */}
            <div className="glass-card animate-fadeInUp stagger-4" style={{ padding: 24 }}>
              <SectionHeader icon={TrendingUp} title="Score Improvement Trend" color="#06b6d4" />
              {trend.length > 0 ? (
                <ResponsiveContainer width="100%" height={220}>
                  <LineChart data={trend}>
                    <CartesianGrid strokeDasharray="3 3" stroke="var(--border-subtle)" />
                    <XAxis dataKey="week" tick={{ fill: 'var(--text-muted)', fontSize: 11 }} />
                    <YAxis domain={[0, 100]} tick={{ fill: 'var(--text-muted)', fontSize: 11 }} />
                    <Tooltip content={<CustomTooltip />} />
                    <Line type="monotone" dataKey="avg_score" name="Avg Score" stroke="#06b6d4" strokeWidth={2.5}
                      dot={{ fill: '#06b6d4', r: 4 }} activeDot={{ r: 6 }} />
                  </LineChart>
                </ResponsiveContainer>
              ) : (
                <div style={{ height: 220, display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-muted)', fontSize: 13 }}>
                  Analyze more code to see trend data
                </div>
              )}
            </div>

            {/* Weak / Strong */}
            <div className="glass-card animate-fadeInUp stagger-5" style={{ padding: 24 }}>
              <SectionHeader icon={Brain} title="Concepts" color="#8b5cf6" />
              {weak.length > 0 && (
                <div style={{ marginBottom: 16 }}>
                  <p style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: 8 }}>Needs Work</p>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                    {weak.slice(0, 4).map((c) => (
                      <div key={c} style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '6px 10px', background: 'rgba(239,68,68,0.08)', borderRadius: 7, border: '1px solid rgba(239,68,68,0.15)' }}>
                        <AlertCircle size={12} color="#ef4444" />
                        <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{c}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              {strong.length > 0 && (
                <div>
                  <p style={{ fontSize: 11, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: 8 }}>Strengths</p>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                    {strong.slice(0, 4).map((c) => (
                      <div key={c} style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '6px 10px', background: 'rgba(16,185,129,0.08)', borderRadius: 7, border: '1px solid rgba(16,185,129,0.15)' }}>
                        <Brain size={12} color="#10b981" />
                        <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{c}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              {weak.length === 0 && strong.length === 0 && (
                <p style={{ color: 'var(--text-muted)', fontSize: 13, textAlign: 'center', marginTop: 20 }}>
                  No concept data yet
                </p>
              )}
            </div>
          </div>

          {/* AI Recommendations */}
          {recs.length > 0 && (
            <div className="glass-card animate-fadeInUp" style={{ padding: 24 }}>
              <SectionHeader icon={Sparkles} title="AI Recommendations" color="#f59e0b" badge="Personalized" />
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: 12 }}>
                {recs.map((r, i) => (
                  <div key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: 10, padding: '14px 16px', background: 'var(--bg-glass)', borderRadius: 10, border: '1px solid var(--border-subtle)' }}>
                    <div style={{ width: 26, height: 26, borderRadius: '50%', background: 'rgba(245,158,11,0.2)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                      <span style={{ fontSize: 12, fontWeight: 700, color: '#fbbf24' }}>{i + 1}</span>
                    </div>
                    <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>{r}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
