import { useState } from 'react'
import api from '../services/api'
import { toast } from 'react-hot-toast'
import { Brain, Send, Lightbulb, Code2, BookOpen, ChevronDown, ChevronUp, Zap } from 'lucide-react'

function CodeBlock({ code }) {
  if (!code) return null
  return <pre className="code-block" style={{ marginTop: 12 }}>{code}</pre>
}

function ResponseSection({ title, content, icon: Icon, color = '#6366f1' }) {
  const [open, setOpen] = useState(true)
  if (!content) return null
  return (
    <div style={{ marginBottom: 16, border: '1px solid var(--border-subtle)', borderRadius: 12, overflow: 'hidden' }}>
      <button onClick={() => setOpen(!open)}
        style={{ width: '100%', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '14px 18px', background: 'var(--bg-glass)', border: 'none', cursor: 'pointer', color: 'var(--text-primary)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <Icon size={16} color={color} />
          <span style={{ fontWeight: 600, fontSize: 14 }}>{title}</span>
        </div>
        {open ? <ChevronUp size={14} color="var(--text-muted)" /> : <ChevronDown size={14} color="var(--text-muted)" />}
      </button>
      {open && (
        <div style={{ padding: '16px 18px', background: 'var(--bg-card)' }}>
          {typeof content === 'string' ? (
            <p style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.7, whiteSpace: 'pre-wrap' }}>{content}</p>
          ) : (
            content
          )}
        </div>
      )}
    </div>
  )
}

function CodeItResponse({ data }) {
  if (!data) return null
  const d = typeof data === 'string' ? JSON.parse(data) : data
  return (
    <div className="animate-fadeIn">
      <ResponseSection title="Explanation" icon={Lightbulb} color="#f59e0b" content={d.explanation} />
      <ResponseSection title="Example Code" icon={Code2} color="#06b6d4" content={<CodeBlock code={d.example_code} />} />
      <ResponseSection title="Best Practice Solution" icon={Zap} color="#6366f1" content={<CodeBlock code={d.best_practice_solution} />} />
      {d.complexity && (
        <ResponseSection title="Complexity Analysis" icon={Brain} color="#8b5cf6"
          content={
            <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
              {[['Time', d.complexity.time], ['Space', d.complexity.space]].map(([k, v]) => (
                <div key={k} style={{ flex: 1, padding: '10px 14px', background: 'var(--bg-glass)', borderRadius: 8, minWidth: 120 }}>
                  <div style={{ fontSize: 11, color: 'var(--text-muted)', marginBottom: 4 }}>{k} Complexity</div>
                  <div style={{ fontFamily: 'var(--font-mono)', fontSize: 16, fontWeight: 700, color: '#818cf8' }}>{v}</div>
                </div>
              ))}
              {d.complexity.explanation && (
                <p style={{ width: '100%', color: 'var(--text-secondary)', fontSize: 13, marginTop: 8 }}>{d.complexity.explanation}</p>
              )}
            </div>
          }
        />
      )}
      {d.key_concepts?.length > 0 && (
        <ResponseSection title="Key Concepts" icon={BookOpen} color="#10b981"
          content={
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
              {d.key_concepts.map((c) => <span key={c} className="badge badge-cyan">{c}</span>)}
            </div>
          }
        />
      )}
    </div>
  )
}

function LearnResponse({ data }) {
  if (!data) return null
  const d = typeof data === 'string' ? JSON.parse(data) : data
  return (
    <div className="animate-fadeIn">
      <ResponseSection title="Beginner Explanation" icon={BookOpen} color="#10b981" content={d.beginner_explanation} />
      <ResponseSection title="Real-World Example" icon={Lightbulb} color="#f59e0b" content={d.real_world_example} />
      {d.key_concepts?.length > 0 && (
        <ResponseSection title="Key Concepts" icon={Brain} color="#6366f1"
          content={
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              {d.key_concepts.map((c, i) => (
                <div key={i} style={{ padding: '10px 14px', background: 'var(--bg-glass)', borderRadius: 8 }}>
                  <div style={{ fontWeight: 600, fontSize: 13, color: 'var(--text-primary)', marginBottom: 4 }}>{c.name}</div>
                  <div style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>{c.description}</div>
                </div>
              ))}
            </div>
          }
        />
      )}
      {d.related_topics?.length > 0 && (
        <ResponseSection title="Related Topics" icon={Zap} color="#8b5cf6"
          content={
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
              {d.related_topics.map((t) => <span key={t} className="badge badge-primary">{t}</span>)}
            </div>
          }
        />
      )}
      {d.learning_tips?.length > 0 && (
        <ResponseSection title="Learning Tips" icon={Lightbulb} color="#f59e0b"
          content={
            <ul style={{ margin: 0, paddingLeft: 18, display: 'flex', flexDirection: 'column', gap: 6 }}>
              {d.learning_tips.map((t, i) => <li key={i} style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.6 }}>{t}</li>)}
            </ul>
          }
        />
      )}
      {d.practice_exercise && (
        <ResponseSection title="Practice Exercise" icon={Code2} color="#06b6d4" content={d.practice_exercise} />
      )}
    </div>
  )
}

export default function CodeMentor() {
  const [question, setQuestion] = useState('')
  const [response, setResponse] = useState(null)
  const [responseType, setResponseType] = useState(null)
  const [loading, setLoading] = useState(null) // 'codeit' | 'learn' | null

  const submit = async (type) => {
    if (!question.trim()) { toast.error('Please enter a question first'); return }
    setLoading(type)
    setResponse(null)
    setResponseType(null)
    try {
      const endpoint = type === 'codeit' ? '/mentor/codeit' : '/mentor/learn'
      const res = await api.post(endpoint, { question })
      setResponse(res.data.data)
      setResponseType(type)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'AI service error. Please try again.')
    } finally {
      setLoading(null)
    }
  }

  return (
    <div>
      {/* Header */}
      <div className="animate-fadeInUp" style={{ marginBottom: 28 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
          <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(99,102,241,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Brain size={20} color="#818cf8" />
          </div>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 24, fontWeight: 700, color: 'var(--text-primary)' }}>Code Mentor</h1>
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>
          Ask any programming question and get structured AI explanations with code examples.
        </p>
      </div>

      {/* Input */}
      <div className="glass-card animate-fadeInUp stagger-1" style={{ padding: 24, marginBottom: 24 }}>
        <label className="label">Your Question</label>
        <textarea
          id="mentor-question"
          className="input"
          style={{ minHeight: 140, fontFamily: 'var(--font-body)', marginBottom: 16, resize: 'vertical' }}
          placeholder="Ask any programming question... e.g. 'How does recursion work?' or 'Explain Big O notation' or 'What is a closure in JavaScript?'"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap' }}>
          <button id="codeit-btn" className="btn-primary" onClick={() => submit('codeit')} disabled={!!loading} style={{ flex: 1 }}>
            {loading === 'codeit' ? (
              <><span className="spinner" style={{ width: 16, height: 16 }} /> Generating...</>
            ) : (
              <><Code2 size={16} /> Code It</>
            )}
          </button>
          <button id="learn-btn" className="btn-secondary" onClick={() => submit('learn')} disabled={!!loading} style={{ flex: 1 }}>
            {loading === 'learn' ? (
              <><span className="spinner" style={{ width: 16, height: 16 }} /> Generating...</>
            ) : (
              <><BookOpen size={16} /> Learn</>
            )}
          </button>
        </div>

        {/* Quick suggestions */}
        <div style={{ marginTop: 14 }}>
          <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 8 }}>Try asking:</p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8 }}>
            {['How does a binary search tree work?', 'What is async/await in Python?', 'Explain memoization', 'What is time complexity?'].map((q) => (
              <button key={q} onClick={() => setQuestion(q)}
                style={{ padding: '5px 12px', background: 'var(--bg-glass)', border: '1px solid var(--border-glass)', borderRadius: 999, fontSize: 12, color: 'var(--text-secondary)', cursor: 'pointer', transition: 'all 0.2s' }}
                onMouseOver={(e) => e.target.style.color = 'var(--text-primary)'}
                onMouseOut={(e) => e.target.style.color = 'var(--text-secondary)'}>
                {q}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Response */}
      {response && (
        <div className="animate-fadeInUp" style={{ marginBottom: 24 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 16 }}>
            <div className={`badge ${responseType === 'codeit' ? 'badge-primary' : 'badge-success'}`}>
              {responseType === 'codeit' ? '⚡ Code It Response' : '📖 Learn Response'}
            </div>
          </div>
          {responseType === 'codeit' ? <CodeItResponse data={response} /> : <LearnResponse data={response} />}
        </div>
      )}
    </div>
  )
}
