import { useState } from 'react'
import Editor from '@monaco-editor/react'
import api from '../services/api'
import { toast } from 'react-hot-toast'
import {
  Bug, Play, BookOpen, Code2, Lightbulb, ChevronDown, ChevronUp,
  AlertTriangle, CheckCircle, Zap, Clock, Target, Award
} from 'lucide-react'

const LANGUAGES = [
  'Python', 'JavaScript', 'TypeScript', 'Java', 'C++', 'C', 'C#',
  'Go', 'Rust', 'PHP', 'Ruby', 'Swift', 'Kotlin', 'SQL', 'HTML/CSS'
]

function MetricBar({ label, value, max = 25, color }) {
  const pct = Math.min((value / max) * 100, 100)
  return (
    <div style={{ marginBottom: 14 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
        <span style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{label}</span>
        <span style={{ fontSize: 13, fontWeight: 700, color }}>{value}/{max}</span>
      </div>
      <div className="metric-bar-track">
        <div className="metric-bar-fill" style={{ width: `${pct}%`, background: color }} />
      </div>
    </div>
  )
}

function ScoreRing({ score }) {
  const color = score >= 80 ? '#10b981' : score >= 60 ? '#6366f1' : score >= 40 ? '#f59e0b' : '#ef4444'
  const label = score >= 80 ? 'Excellent' : score >= 60 ? 'Good' : score >= 40 ? 'Fair' : 'Needs Work'
  const circumference = 2 * Math.PI * 52
  const dash = (score / 100) * circumference
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6 }}>
      <svg width="130" height="130" viewBox="0 0 130 130">
        <circle cx="65" cy="65" r="52" fill="none" stroke="var(--border-subtle)" strokeWidth="10" />
        <circle cx="65" cy="65" r="52" fill="none" stroke={color} strokeWidth="10"
          strokeDasharray={`${dash} ${circumference}`}
          strokeDashoffset={circumference * 0.25}
          strokeLinecap="round"
          style={{ transition: 'stroke-dasharray 1.2s ease' }} />
        <text x="65" y="60" textAnchor="middle" fill={color} fontSize="28" fontWeight="800" fontFamily="Outfit,sans-serif">{Math.round(score)}</text>
        <text x="65" y="78" textAnchor="middle" fill="var(--text-muted)" fontSize="11" fontFamily="Inter,sans-serif">/ 100</text>
      </svg>
      <span className={`badge ${score >= 80 ? 'badge-success' : score >= 60 ? 'badge-primary' : score >= 40 ? 'badge-warning' : 'badge-danger'}`}>
        {label}
      </span>
    </div>
  )
}

function Collapsible({ title, icon: Icon, color, children, defaultOpen = true }) {
  const [open, setOpen] = useState(defaultOpen)
  return (
    <div style={{ border: '1px solid var(--border-subtle)', borderRadius: 12, overflow: 'hidden', marginBottom: 14 }}>
      <button onClick={() => setOpen(!open)}
        style={{ width: '100%', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '14px 18px', background: 'var(--bg-glass)', border: 'none', cursor: 'pointer', color: 'var(--text-primary)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 9 }}>
          <Icon size={16} color={color} />
          <span style={{ fontWeight: 600, fontSize: 14 }}>{title}</span>
        </div>
        {open ? <ChevronUp size={14} color="var(--text-muted)" /> : <ChevronDown size={14} color="var(--text-muted)" />}
      </button>
      {open && <div style={{ padding: '16px 18px', background: 'var(--bg-card)' }}>{children}</div>}
    </div>
  )
}

function ErrorList({ items, color, label }) {
  if (!items?.length) return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '8px 12px', background: 'rgba(16,185,129,0.08)', borderRadius: 8 }}>
      <CheckCircle size={14} color="#10b981" />
      <span style={{ fontSize: 13, color: '#10b981' }}>No {label} detected</span>
    </div>
  )
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
      {items.map((e, i) => (
        <div key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: 8, padding: '8px 12px', background: `${color}10`, borderRadius: 8, border: `1px solid ${color}20` }}>
          <AlertTriangle size={14} color={color} style={{ marginTop: 1, flexShrink: 0 }} />
          <span style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>{e}</span>
        </div>
      ))}
    </div>
  )
}

export default function BugVault() {
  const [lang, setLang] = useState('Python')
  const [problem, setProblem] = useState('')
  const [code, setCode] = useState('# Paste your code here...\n')
  const [loading, setLoading] = useState(false)
  const [learnLoading, setLearnLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [learnResult, setLearnResult] = useState(null)
  const [errorMsg, setErrorMsg] = useState(null)
  const editorTheme = document.documentElement.classList.contains('light') ? 'vs-light' : 'vs-dark'

  const analyze = async () => {
    if (!code.trim() || code.trim() === '# Paste your code here...') {
      toast.error('Please enter some code to analyze')
      return
    }
    setLoading(true)
    setResult(null)
    setLearnResult(null)
    setErrorMsg(null)
    try {
      const res = await api.post('/bugvault/analyze', {
        code,
        language: lang.split('/')[0],
        problem_statement: problem,
      })
      if (res.data?.error) {
        const msg = res.data.message || 'AI analysis unavailable. Please try again.'
        setErrorMsg(msg)
        toast.error(msg)
        return
      }
      setResult(res.data)
      if (res.data.micro_challenge_generated) {
        toast.success(`🎯 Micro-challenge unlocked! Check your dashboard.`, { duration: 5000 })
      }
    } catch (err) {
      const msg = err.response?.data?.detail || 'Analysis failed. Please try again.'
      setErrorMsg(msg)
      toast.error(msg)
    } finally {
      setLoading(false)
    }
  }

  const learnFromErrors = async () => {
    if (!result?.submission_id) return
    setLearnLoading(true)
    try {
      const res = await api.post('/bugvault/learn', { submission_id: result.submission_id })
      setLearnResult(res.data.data)
    } catch {
      toast.error('Failed to generate learning response.')
    } finally {
      setLearnLoading(false)
    }
  }

  const metrics = result?.metrics
  const errors = result?.error_analysis

  return (
    <div>
      {/* Header */}
      <div className="animate-fadeInUp" style={{ marginBottom: 28 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
          <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(6,182,212,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Bug size={20} color="#22d3ee" />
          </div>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 24, fontWeight: 700, color: 'var(--text-primary)' }}>Bug Vault</h1>
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>
          Paste your code for deep AI analysis — metric scoring, error detection, and optimized debugged code.
        </p>
      </div>

      {errorMsg && (
        <div className="glass-card" style={{ padding: 16, marginBottom: 20, borderColor: 'rgba(239,68,68,0.4)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12 }}>
          <span style={{ color: '#ef4444', fontSize: 14 }}>{errorMsg}</span>
          <button type="button" className="btn-secondary" onClick={analyze} disabled={loading}>Retry</button>
        </div>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24 }}>
        {/* LEFT: Input Panel */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          {/* Problem Statement */}
          <div className="glass-card animate-fadeInUp" style={{ padding: 20 }}>
            <label className="label">Problem Statement <span style={{ color: 'var(--text-muted)' }}>(optional)</span></label>
            <textarea
              id="problem-statement"
              className="input"
              style={{ minHeight: 80, resize: 'vertical' }}
              placeholder="Describe what this code is supposed to do..."
              value={problem}
              onChange={(e) => setProblem(e.target.value)}
            />
          </div>

          {/* Language + Editor */}
          <div className="glass-card animate-fadeInUp stagger-1" style={{ padding: 20 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
              <label className="label" style={{ margin: 0 }}>Code Editor</label>
              <select id="language-select" className="select" value={lang} onChange={(e) => setLang(e.target.value)} style={{ width: 'auto', padding: '6px 36px 6px 12px' }}>
                {LANGUAGES.map((l) => <option key={l} value={l}>{l}</option>)}
              </select>
            </div>
            <div style={{ border: '1px solid var(--border-glass)', borderRadius: 10, overflow: 'hidden' }}>
              <Editor
                height="320px"
                language={lang.toLowerCase().replace('c++', 'cpp').replace('c#', 'csharp').replace('html/css', 'html').replace('typescript', 'typescript')}
                value={code}
                onChange={(v) => setCode(v || '')}
                theme={editorTheme}
                options={{
                  minimap: { enabled: false },
                  fontSize: 13,
                  lineHeight: 1.6,
                  padding: { top: 12, bottom: 12 },
                  scrollBeyondLastLine: false,
                  wordWrap: 'on',
                  fontFamily: "'JetBrains Mono', monospace",
                  fontLigatures: true,
                }}
              />
            </div>
            <button id="analyze-btn" className="btn-primary" onClick={analyze} disabled={loading}
              style={{ width: '100%', justifyContent: 'center', padding: '13px', marginTop: 14 }}>
              {loading
                ? <><span className="spinner" style={{ width: 16, height: 16 }} /> Analyzing...</>
                : <><Play size={16} /> Analyze & Debug</>}
            </button>
          </div>
        </div>

        {/* RIGHT: Results Panel */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          {!result && !loading && (
            <div className="glass-card" style={{ padding: 40, textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', minHeight: 300 }}>
              <div style={{ width: 60, height: 60, borderRadius: '50%', background: 'rgba(6,182,212,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: 16 }}>
                <Bug size={28} color="var(--text-muted)" />
              </div>
              <p style={{ color: 'var(--text-secondary)', fontSize: 15, fontWeight: 600, marginBottom: 8 }}>Analysis results will appear here</p>
              <p style={{ color: 'var(--text-muted)', fontSize: 13 }}>Paste your code and click "Analyze & Debug"</p>
            </div>
          )}

          {result && (
            <div className="animate-fadeIn">
              {/* Score Card */}
              <div className="glass-card" style={{ padding: 24, marginBottom: 14 }}>
                <div style={{ display: 'flex', gap: 24, alignItems: 'center', flexWrap: 'wrap' }}>
                  <ScoreRing score={metrics?.total_score ?? 0} />
                  <div style={{ flex: 1, minWidth: 220 }}>
                    <h3 style={{ fontFamily: 'var(--font-display)', fontWeight: 600, color: 'var(--text-primary)', marginBottom: 16, fontSize: 14 }}>
                      <Award size={14} style={{ marginRight: 6, verticalAlign: 'middle', color: '#f59e0b' }} />
                      Metric Breakdown
                    </h3>
                    <MetricBar label="Correctness"     value={metrics?.correctness     ?? 0} max={25} color="#10b981" />
                    <MetricBar label="Readability"     value={metrics?.readability     ?? 0} max={25} color="#6366f1" />
                    <MetricBar label="Maintainability" value={metrics?.maintainability ?? 0} max={25} color="#8b5cf6" />
                    <MetricBar label="Efficiency"      value={metrics?.efficiency      ?? 0} max={25} color="#06b6d4" />
                  </div>
                </div>
                {metrics?.justification && (
                  <p style={{ marginTop: 14, padding: '10px 14px', background: 'var(--bg-glass)', borderRadius: 8, fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>
                    {metrics.justification}
                  </p>
                )}
                {result.weak_concept && (
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 10 }}>
                    <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>Weak concept:</span>
                    <span className="badge badge-warning">{result.weak_concept}</span>
                  </div>
                )}
                {result.micro_challenge && (
                  <div style={{ marginTop: 12, padding: '10px 14px', background: 'rgba(245,158,11,0.08)', border: '1px solid rgba(245,158,11,0.2)', borderRadius: 8 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
                      <Target size={14} color="#f59e0b" />
                      <span style={{ fontSize: 13, fontWeight: 600, color: '#fbbf24' }}>Challenge Unlocked!</span>
                    </div>
                    <p style={{ fontSize: 12, color: 'var(--text-secondary)' }}>{result.micro_challenge.title} · {result.micro_challenge.difficulty}</p>
                  </div>
                )}
              </div>

              {/* Error Analysis */}
              <Collapsible title="Error Analysis" icon={AlertTriangle} color="#ef4444">
                <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
                  <div>
                    <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.5px' }}>Syntax Errors</p>
                    <ErrorList items={errors?.syntax_errors} color="#ef4444" label="syntax errors" />
                  </div>
                  <div>
                    <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.5px' }}>Logic Errors</p>
                    <ErrorList items={errors?.logic_errors} color="#f59e0b" label="logic errors" />
                  </div>
                  <div>
                    <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.5px' }}>Runtime Risks</p>
                    <ErrorList items={errors?.runtime_risks} color="#8b5cf6" label="runtime risks" />
                  </div>
                </div>
              </Collapsible>

              {/* Debugged Code */}
              {result.debugged_code && (
                <Collapsible title="Debugged & Optimized Code" icon={Code2} color="#10b981">
                  <pre className="code-block">{result.debugged_code}</pre>
                </Collapsible>
              )}

              {/* Optimization Suggestions */}
              {result.optimization_suggestions?.length > 0 && (
                <Collapsible title="Optimization Suggestions" icon={Zap} color="#6366f1">
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                    {result.optimization_suggestions.map((s, i) => (
                      <div key={i} style={{ padding: '12px 14px', background: 'var(--bg-glass)', borderRadius: 8 }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
                          <span style={{ fontSize: 13, fontWeight: 600, color: 'var(--text-primary)' }}>{s.title}</span>
                          <span className={`badge ${s.impact === 'High' ? 'badge-danger' : s.impact === 'Medium' ? 'badge-warning' : 'badge-success'}`} style={{ fontSize: 10 }}>
                            {s.impact}
                          </span>
                        </div>
                        <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>{s.description}</p>
                      </div>
                    ))}
                  </div>
                </Collapsible>
              )}

              {/* Complexity */}
              {result.complexity && (
                <Collapsible title="Complexity Analysis" icon={Clock} color="#8b5cf6">
                  <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
                    {[['Time', result.complexity.time], ['Space', result.complexity.space]].map(([k, v]) => (
                      <div key={k} style={{ flex: 1, padding: '12px 16px', background: 'var(--bg-glass)', borderRadius: 8, minWidth: 120 }}>
                        <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 4 }}>{k} Complexity</div>
                        <div style={{ fontFamily: 'var(--font-mono)', fontSize: 18, fontWeight: 700, color: '#818cf8' }}>{v || 'N/A'}</div>
                      </div>
                    ))}
                    {result.complexity.explanation && (
                      <p style={{ width: '100%', color: 'var(--text-secondary)', fontSize: 13, marginTop: 4, lineHeight: 1.6 }}>{result.complexity.explanation}</p>
                    )}
                  </div>
                </Collapsible>
              )}

              {/* Learn button */}
              <button id="learn-from-errors-btn" className="btn-secondary" onClick={learnFromErrors} disabled={learnLoading}
                style={{ width: '100%', justifyContent: 'center', padding: '13px' }}>
                {learnLoading
                  ? <><span className="spinner" style={{ width: 16, height: 16 }} /> Generating Learning...</>
                  : <><BookOpen size={16} /> Learn From These Errors</>}
              </button>

              {/* Learn Response */}
              {learnResult && (
                <div className="glass-card animate-fadeIn" style={{ padding: 22, marginTop: 4 }}>
                  <h3 style={{ fontFamily: 'var(--font-display)', fontWeight: 600, color: 'var(--text-primary)', marginBottom: 14, fontSize: 15 }}>
                    <Lightbulb size={15} style={{ marginRight: 8, verticalAlign: 'middle', color: '#f59e0b' }} />
                    Learning Insights
                  </h3>
                  {learnResult.why_errors_occurred && (
                    <div style={{ marginBottom: 14 }}>
                      <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 6, textTransform: 'uppercase', letterSpacing: '0.5px' }}>Why These Errors Occurred</p>
                      <p style={{ fontSize: 14, color: 'var(--text-secondary)', lineHeight: 1.7 }}>{learnResult.why_errors_occurred}</p>
                    </div>
                  )}
                  {learnResult.step_by_step_fix?.length > 0 && (
                    <div style={{ marginBottom: 14 }}>
                      <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.5px' }}>How to Fix It</p>
                      <ol style={{ margin: 0, paddingLeft: 18, display: 'flex', flexDirection: 'column', gap: 6 }}>
                        {learnResult.step_by_step_fix.map((s, i) => (
                          <li key={i} style={{ fontSize: 14, color: 'var(--text-secondary)', lineHeight: 1.6 }}>{s}</li>
                        ))}
                      </ol>
                    </div>
                  )}
                  {learnResult.best_practices?.length > 0 && (
                    <div>
                      <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.5px' }}>Best Practices</p>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                        {learnResult.best_practices.map((p, i) => (
                          <div key={i} style={{ display: 'flex', gap: 8 }}>
                            <CheckCircle size={14} color="#10b981" style={{ marginTop: 3, flexShrink: 0 }} />
                            <span style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>{p}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
