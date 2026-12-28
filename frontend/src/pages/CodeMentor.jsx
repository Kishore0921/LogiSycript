import { useState } from 'react'
import api from '../services/api'
import { toast } from 'react-hot-toast'
import {
  Brain, Lightbulb, Code2, BookOpen, ChevronDown, ChevronUp,
  Zap, Copy, Check, RotateCcw
} from 'lucide-react'

const LANGUAGES = ['General', 'Python', 'JavaScript', 'TypeScript', 'Java', 'C++', 'C', 'Go', 'Rust']

function CodeBlock({ code }) {
  const [copied, setCopied] = useState(false)
  if (!code) return null

  const copy = () => {
    navigator.clipboard.writeText(code)
    setCopied(true)
    toast.success('Code copied!')
    setTimeout(() => setCopied(false), 1800)
  }

  return (
    <div style={{ position: 'relative', marginTop: 10 }}>
      <button
        type="button"
        onClick={copy}
        className="btn-secondary"
        style={{ position: 'absolute', top: 10, right: 10, padding: '4px 10px', fontSize: 11, zIndex: 2 }}
      >
        {copied ? <><Check size={12} /> Copied</> : <><Copy size={12} /> Copy</>}
      </button>
      <pre className="code-block" style={{ marginTop: 0, paddingRight: 80 }}>{code}</pre>
    </div>
  )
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
      {d.problem_understanding && <ResponseSection title="Problem Understanding" icon={Brain} color="#818cf8" content={d.problem_understanding} />}
      {d.logical_approach && <ResponseSection title="Logical Approach" icon={Lightbulb} color="#f59e0b" content={d.logical_approach} />}
      {d.step_by_step_explanation?.length > 0 && (
        <ResponseSection title="Step-by-Step Explanation" icon={BookOpen} color="#10b981"
          content={
            <ol style={{ margin: 0, paddingLeft: 18, display: 'flex', flexDirection: 'column', gap: 6 }}>
              {d.step_by_step_explanation.map((s, i) => <li key={i} style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.6 }}>{s}</li>)}
            </ol>
          }
        />
      )}
      {d.algorithm && <ResponseSection title="Algorithm" icon={Zap} color="#8b5cf6" content={d.algorithm} />}
      <ResponseSection title="Explanation" icon={Lightbulb} color="#f59e0b" content={d.explanation} />
      <ResponseSection title="Example Code" icon={Code2} color="#06b6d4" content={<CodeBlock code={d.example_code} />} />
      {d.implementation_explanation && <ResponseSection title="Implementation Walkthrough" icon={BookOpen} color="#10b981" content={d.implementation_explanation} />}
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
      {d.alternative_approaches?.length > 0 && (
        <ResponseSection title="Alternative Approaches" icon={Lightbulb} color="#06b6d4"
          content={
            <ul style={{ margin: 0, paddingLeft: 18, display: 'flex', flexDirection: 'column', gap: 6 }}>
              {d.alternative_approaches.map((a, i) => <li key={i} style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.6 }}>{a}</li>)}
            </ul>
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
      {d.concept_introduction && <ResponseSection title="Concept Introduction" icon={Brain} color="#818cf8" content={d.concept_introduction} />}
      {d.definition && <ResponseSection title="Definition" icon={BookOpen} color="#06b6d4" content={d.definition} />}
      <ResponseSection title="Explanation" icon={BookOpen} color="#10b981" content={d.beginner_explanation} />
      <ResponseSection title="Real-World Example" icon={Lightbulb} color="#f59e0b" content={d.real_world_example} />
      {d.key_concepts?.length > 0 && (
        <ResponseSection title="Important Terminology & Concepts" icon={Brain} color="#6366f1"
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
      {d.code_implementation && <ResponseSection title="Code Implementation" icon={Code2} color="#06b6d4" content={<CodeBlock code={d.code_implementation} />} />}
      {d.code_walkthrough && <ResponseSection title="Code Walkthrough" icon={BookOpen} color="#8b5cf6" content={d.code_walkthrough} />}
      {d.common_mistakes?.length > 0 && (
        <ResponseSection title="Common Mistakes" icon={Lightbulb} color="#ef4444"
          content={
            <ul style={{ margin: 0, paddingLeft: 18, display: 'flex', flexDirection: 'column', gap: 6 }}>
              {d.common_mistakes.map((m, i) => <li key={i} style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.6 }}>{m}</li>)}
            </ul>
          }
        />
      )}
      {d.practical_applications?.length > 0 && (
        <ResponseSection title="Practical Applications" icon={Zap} color="#10b981"
          content={
            <ul style={{ margin: 0, paddingLeft: 18, display: 'flex', flexDirection: 'column', gap: 6 }}>
              {d.practical_applications.map((p, i) => <li key={i} style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.6 }}>{p}</li>)}
            </ul>
          }
        />
      )}
      {d.knowledge_check_questions?.length > 0 && (
        <ResponseSection title="Knowledge Check" icon={Brain} color="#f59e0b"
          content={
            <ol style={{ margin: 0, paddingLeft: 18, display: 'flex', flexDirection: 'column', gap: 6 }}>
              {d.knowledge_check_questions.map((q, i) => <li key={i} style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.6 }}>{q}</li>)}
            </ol>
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
  const [language, setLanguage] = useState('General')
  const [response, setResponse] = useState(null)
  const [responseType, setResponseType] = useState(null)
  const [loading, setLoading] = useState(null)
  const [errorMsg, setErrorMsg] = useState(null)

  const submit = async (type) => {
    if (!question.trim()) { toast.error('Please enter a question first'); return }
    setLoading(type)
    setResponse(null)
    setResponseType(type)
    setErrorMsg(null)
    try {
      const endpoint = type === 'codeit' ? '/mentor/codeit' : '/mentor/learn'
      const res = await api.post(endpoint, { question, language })
      setResponse(res.data.data)
    } catch (err) {
      const msg = err.response?.data?.detail || 'AI service error. Please try again.'
      setErrorMsg(msg)
      toast.error(msg)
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
          Ask any programming question or concept and get structured AI guidance.
        </p>
      </div>

      {/* Input */}
      <div className="glass-card animate-fadeInUp stagger-1" style={{ padding: 24, marginBottom: 24 }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12, flexWrap: 'wrap', gap: 10 }}>
          <label className="label" style={{ margin: 0 }}>Your Question or Concept</label>
          <select className="input" style={{ width: 160, padding: '6px 10px', fontSize: 13 }} value={language} onChange={(e) => setLanguage(e.target.value)}>
            {LANGUAGES.map((l) => <option key={l} value={l}>{l}</option>)}
          </select>
        </div>
        <textarea
          id="mentor-question"
          className="input"
          style={{ minHeight: 140, fontFamily: 'var(--font-body)', marginBottom: 16, resize: 'vertical' }}
          placeholder="Ask any programming question... e.g. 'How does recursion work?' or 'Implement binary search'"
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
                style={{ padding: '5px 12px', background: 'var(--bg-glass)', border: '1px solid var(--border-glass)', borderRadius: 999, fontSize: 12, color: 'var(--text-secondary)', cursor: 'pointer', transition: 'all 0.2s' }}>
                {q}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Error + Retry */}
      {errorMsg && (
        <div className="glass-card" style={{ padding: 20, marginBottom: 24, borderColor: 'rgba(239,68,68,0.4)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12 }}>
          <span style={{ color: '#ef4444', fontSize: 14 }}>{errorMsg}</span>
          <button className="btn-secondary" onClick={() => submit(responseType || 'codeit')}>
            <RotateCcw size={14} /> Retry
          </button>
        </div>
      )}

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
