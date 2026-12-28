import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import Editor from '@monaco-editor/react'
import api from '../services/api'
import { toast } from 'react-hot-toast'
import { ArrowLeft, CheckCircle, Play, Send, Target } from 'lucide-react'

export default function ChallengeDetail() {
  const { id } = useParams()
  const [challenge, setChallenge] = useState(null)
  const [code, setCode] = useState('')
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [completing, setCompleting] = useState(false)
  const [execResult, setExecResult] = useState(null)

  const editorTheme = document.documentElement.classList.contains('light') ? 'vs-light' : 'vs-dark'

  useEffect(() => {
    api.get(`/challenges/${id}`)
      .then((res) => {
        setChallenge(res.data)
        setCode(res.data.submission_code || res.data.starter_code || '# Write your solution here\n')
      })
      .catch(() => toast.error('Challenge not found'))
      .finally(() => setLoading(false))
  }, [id])

  const handleSubmit = async () => {
    if (!code.trim()) return toast.error('Please enter your solution code')
    setSubmitting(true)
    try {
      const res = await api.post('/challenges/submit', { challenge_id: Number(id), code })
      setExecResult(res.data.execution_result)
      toast.success('Solution saved!')
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Submission failed')
    } finally {
      setSubmitting(false)
    }
  }

  const handleComplete = async () => {
    setCompleting(true)
    try {
      const res = await api.post('/challenges/complete', { challenge_id: Number(id), code })
      setChallenge((prev) => ({ ...prev, status: 'Completed' }))
      toast.success(res.data.message)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to complete challenge')
    } finally {
      setCompleting(false)
    }
  }

  if (loading) {
    return <div style={{ padding: 60, textAlign: 'center' }}><span className="spinner" style={{ width: 32, height: 32 }} /></div>
  }

  if (!challenge) {
    return (
      <div className="glass-card" style={{ padding: 40, textAlign: 'center' }}>
        <p style={{ color: 'var(--text-secondary)', marginBottom: 16 }}>Challenge not found.</p>
        <Link to="/challenges" className="btn-primary">Back to Challenges</Link>
      </div>
    )
  }

  return (
    <div>
      <div style={{ marginBottom: 20 }}>
        <Link to="/challenges" style={{ display: 'inline-flex', alignItems: 'center', gap: 6, color: 'var(--text-secondary)', fontSize: 13, textDecoration: 'none' }}>
          <ArrowLeft size={14} /> Back to Challenges
        </Link>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.2fr', gap: 20 }}>
        {/* Left: Description */}
        <div className="glass-card" style={{ padding: 24, display: 'flex', flexDirection: 'column', gap: 16 }}>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            <span className="badge badge-cyan">{challenge.language || 'Python'}</span>
            <span className="badge badge-warning">{challenge.difficulty}</span>
            <span className={`badge ${challenge.status === 'Completed' ? 'badge-success' : 'badge-primary'}`}>
              {challenge.status}
            </span>
          </div>

          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 22, fontWeight: 700, color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: 8 }}>
            <Target size={20} color="#fbbf24" /> {challenge.title}
          </h1>

          <p style={{ fontSize: 14, color: 'var(--text-secondary)', lineHeight: 1.7, whiteSpace: 'pre-wrap' }}>
            {challenge.description}
          </p>

          {challenge.learning_objective && (
            <div style={{ padding: 14, background: 'var(--bg-glass)', borderRadius: 10 }}>
              <div style={{ fontSize: 12, fontWeight: 600, color: '#818cf8', marginBottom: 4 }}>Learning Objective</div>
              <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{challenge.learning_objective}</div>
            </div>
          )}

          {challenge.expected_io && (
            <div style={{ padding: 14, background: 'var(--bg-glass)', borderRadius: 10 }}>
              <div style={{ fontSize: 12, fontWeight: 600, color: '#22d3ee', marginBottom: 4 }}>Expected Input / Output</div>
              <pre style={{ margin: 0, fontSize: 12, fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', whiteSpace: 'pre-wrap' }}>{challenge.expected_io}</pre>
            </div>
          )}

          {challenge.constraints && (
            <div style={{ padding: 14, background: 'var(--bg-glass)', borderRadius: 10 }}>
              <div style={{ fontSize: 12, fontWeight: 600, color: '#fbbf24', marginBottom: 4 }}>Constraints</div>
              <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{challenge.constraints}</div>
            </div>
          )}

          {challenge.test_cases?.length > 0 && (
            <div>
              <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 8 }}>Test Cases</div>
              <ul style={{ margin: 0, paddingLeft: 18, display: 'flex', flexDirection: 'column', gap: 6 }}>
                {challenge.test_cases.map((tc, i) => (
                  <li key={i} style={{ fontSize: 13, color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>{tc}</li>
                ))}
              </ul>
            </div>
          )}
        </div>

        {/* Right: Editor & Actions */}
        <div className="glass-card" style={{ padding: 20, display: 'flex', flexDirection: 'column', gap: 14 }}>
          <div style={{ height: 380, borderRadius: 10, overflow: 'hidden', border: '1px solid var(--border-subtle)' }}>
            <Editor
              height="100%"
              language={(challenge.language || 'python').toLowerCase()}
              theme={editorTheme}
              value={code}
              onChange={(val) => setCode(val || '')}
              options={{ minimap: { enabled: false }, fontSize: 14 }}
            />
          </div>

          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
            <button className="btn-secondary" onClick={handleSubmit} disabled={submitting} style={{ flex: 1 }}>
              {submitting ? <span className="spinner" style={{ width: 14, height: 14 }} /> : <Send size={14} />}
              Save Solution
            </button>
            <button className="btn-primary" onClick={handleComplete} disabled={completing || challenge.status === 'Completed'} style={{ flex: 1 }}>
              {completing ? <span className="spinner" style={{ width: 14, height: 14 }} /> : <CheckCircle size={14} />}
              {challenge.status === 'Completed' ? 'Completed' : 'Mark Completed'}
            </button>
          </div>

          {execResult && (
            <div style={{ padding: 14, background: 'var(--bg-primary)', borderRadius: 10, border: '1px solid var(--border-subtle)' }}>
              <div style={{ fontSize: 12, fontWeight: 600, color: 'var(--text-muted)', marginBottom: 6, display: 'flex', alignItems: 'center', gap: 6 }}>
                <Play size={12} /> Execution Output
              </div>
              <pre style={{ margin: 0, fontSize: 12, fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', whiteSpace: 'pre-wrap' }}>
                {execResult.executed ? (execResult.stdout || execResult.stderr || '(no output)') : execResult.message}
              </pre>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
