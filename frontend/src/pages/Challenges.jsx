import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../services/api'
import { Target, CheckCircle, Clock, ArrowRight } from 'lucide-react'

export default function Challenges() {
  const [challenges, setChallenges] = useState([])
  const [loading, setLoading] = useState(true)
  const [statusFilter, setStatusFilter] = useState('')
  const [difficultyFilter, setDifficultyFilter] = useState('')

  useEffect(() => {
    let active = true
    api.get('/challenges', {
      params: { status: statusFilter, difficulty: difficultyFilter }
    })
      .then((res) => { if (active) setChallenges(res.data) })
      .catch(console.error)
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [statusFilter, difficultyFilter])

  return (
    <div>
      <div className="animate-fadeInUp" style={{ marginBottom: 28, display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 16 }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
            <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(245,158,11,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Target size={20} color="#fbbf24" />
            </div>
            <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 24, fontWeight: 700, color: 'var(--text-primary)' }}>
              Adaptive Micro-Challenges
            </h1>
          </div>
          <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>
            Targeted coding challenges generated automatically when your Bug Vault score is 65 or below.
          </p>
        </div>

        <div style={{ display: 'flex', gap: 10 }}>
          <select className="input" style={{ width: 140, height: 38, fontSize: 13 }} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All Statuses</option>
            <option value="Pending">Pending</option>
            <option value="Completed">Completed</option>
          </select>
          <select className="input" style={{ width: 140, height: 38, fontSize: 13 }} value={difficultyFilter} onChange={(e) => setDifficultyFilter(e.target.value)}>
            <option value="">All Difficulties</option>
            <option value="Easy">Easy</option>
            <option value="Medium">Medium</option>
            <option value="Hard">Hard</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div style={{ padding: 60, textAlign: 'center' }}><span className="spinner" style={{ width: 28, height: 28 }} /></div>
      ) : challenges.length === 0 ? (
        <div className="glass-card" style={{ padding: 60, textAlign: 'center' }}>
          <Target size={44} color="var(--text-muted)" style={{ marginBottom: 14 }} />
          <h3 style={{ fontSize: 18, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 6 }}>No challenges yet</h3>
          <p style={{ fontSize: 14, color: 'var(--text-muted)', marginBottom: 20 }}>
            Analyze code in Bug Vault to unlock personalized micro-challenges tailored to your weak concepts.
          </p>
          <Link to="/bugvault" className="btn-primary">Go to Bug Vault</Link>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: 16 }}>
          {challenges.map((c) => (
            <div key={c.id} className="glass-card" style={{ padding: 20, display: 'flex', flexDirection: 'column', justifyContent: 'space-between', gap: 14 }}>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 10 }}>
                  <span className={`badge ${c.difficulty === 'Easy' ? 'badge-success' : c.difficulty === 'Medium' ? 'badge-warning' : 'badge-danger'}`}>
                    {c.difficulty}
                  </span>
                  <span className={`badge ${c.status === 'Completed' ? 'badge-primary' : 'badge-cyan'}`} style={{ display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                    {c.status === 'Completed' ? <CheckCircle size={12} /> : <Clock size={12} />}
                    {c.status}
                  </span>
                </div>
                <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 16, fontWeight: 700, color: 'var(--text-primary)', marginBottom: 8 }}>
                  {c.title}
                </h3>
                <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: 10 }}>
                  {c.description.slice(0, 140)}{c.description.length > 140 ? '...' : ''}
                </p>
                {c.learning_objective && (
                  <p style={{ fontSize: 12, color: 'var(--text-muted)' }}>
                    <strong>Objective:</strong> {c.learning_objective}
                  </p>
                )}
              </div>
              <Link to={`/challenges/${c.id}`} className="btn-secondary" style={{ justifyContent: 'center' }}>
                {c.status === 'Completed' ? 'Review Solution' : 'Solve Challenge'} <ArrowRight size={14} />
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
