import { Link } from 'react-router-dom'
import { Zap, Brain, Bug, BarChart2, Target, Sparkles, Shield, ArrowRight, CheckCircle, Star, Code2, Users, TrendingUp, ChevronRight } from 'lucide-react'

const features = [
  { icon: Brain,    title: 'AI Code Mentor',       color: '#6366f1', desc: 'Ask programming questions and get structured explanations with code examples, best practices, and complexity analysis.' },
  { icon: Bug,      title: 'Bug Vault',             color: '#06b6d4', desc: 'Deep-dive code analysis with metric scoring (0–100), error detection, debugged code, and optimization suggestions.' },
  { icon: BarChart2, title: 'Learning Analytics',  color: '#10b981', desc: 'Track your progress with visual charts: topic frequency, mistake patterns, improvement trends, and weak concept detection.' },
  { icon: Target,   title: 'Adaptive Challenges',  color: '#f59e0b', desc: 'Automatically generated micro-challenges tailored to your weak spots whenever your code scores below 65/100.' },
  { icon: Sparkles, title: 'Personalized Learning', color: '#8b5cf6', desc: 'AI-powered recommendations based on your error patterns and topic history to guide your next learning steps.' },
  { icon: Shield,   title: 'Secure & Private',     color: '#ef4444', desc: 'Your code and learning data are securely stored with JWT authentication and industry-standard encryption.' },
]

const steps = [
  { n: '01', title: 'Sign Up Free',          desc: 'Create your account in seconds with email or OAuth.' },
  { n: '02', title: 'Ask or Paste Code',     desc: 'Use the Code Mentor to ask questions or the Bug Vault to analyze code.' },
  { n: '03', title: 'Get AI Insights',       desc: 'Receive structured explanations, metric scores, and debugged code.' },
  { n: '04', title: 'Track & Improve',       desc: 'Watch your analytics improve as you complete challenges and learn.' },
]

const techStack = ['React.js', 'FastAPI', 'SQLite', 'OpenAI API', 'Tailwind CSS', 'Monaco Editor', 'JWT Auth', 'Recharts']

const stats = [
  { value: '10+', label: 'Languages Supported' },
  { value: '6',   label: 'Core Modules' },
  { value: '100', label: 'Point Metric Score' },
  { value: 'AI',  label: 'Powered Engine' },
]

export default function LandingPage() {
  return (
    <div style={{ minHeight: '100vh', background: 'var(--bg-primary)', overflowX: 'hidden' }}>

      {/* ── Nav ─────────────────────────────────────────────────────── */}
      <nav style={{
        display: 'flex', alignItems: 'center', justifyContent: 'space-between',
        padding: '0 40px', height: 64,
        borderBottom: '1px solid var(--border-subtle)',
        background: 'rgba(10,11,15,0.8)', backdropFilter: 'blur(20px)',
        position: 'sticky', top: 0, zIndex: 100,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div style={{ width: 34, height: 34, borderRadius: 9, background: 'var(--gradient-primary)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Zap size={16} color="#fff" />
          </div>
          <span style={{ fontFamily: 'var(--font-display)', fontWeight: 700, fontSize: 18, color: 'var(--text-primary)' }}>
            LogiSycript
          </span>
        </div>
        <div style={{ display: 'flex', gap: 12 }}>
          <Link to="/login" className="btn-secondary" style={{ padding: '8px 18px' }}>Log In</Link>
          <Link to="/register" className="btn-primary" style={{ padding: '8px 18px' }}>Get Started</Link>
        </div>
      </nav>

      {/* ── Hero ────────────────────────────────────────────────────── */}
      <section style={{ position: 'relative', padding: '100px 40px 80px', textAlign: 'center', overflow: 'hidden' }}>
        {/* Ambient glow */}
        <div style={{
          position: 'absolute', top: '-100px', left: '50%', transform: 'translateX(-50%)',
          width: '800px', height: '600px',
          background: 'radial-gradient(ellipse at center, rgba(99,102,241,0.15) 0%, transparent 70%)',
          pointerEvents: 'none',
        }} />

        <div className="animate-fadeInUp" style={{ maxWidth: 800, margin: '0 auto', position: 'relative' }}>
          <div className="badge badge-primary" style={{ marginBottom: 20, fontSize: 12 }}>
            ✨ AI-Powered Learning Platform
          </div>
          <h1 style={{
            fontFamily: 'var(--font-display)', fontSize: 'clamp(40px, 7vw, 72px)',
            fontWeight: 800, lineHeight: 1.1, marginBottom: 24, color: 'var(--text-primary)',
          }}>
            Master the{' '}
            <span className="gradient-text">Logic of Syntax</span>
          </h1>
          <p style={{ fontSize: 'clamp(16px, 2vw, 20px)', color: 'var(--text-secondary)', lineHeight: 1.7, maxWidth: 600, margin: '0 auto 40px' }}>
            LogiSycript is your AI-powered coding mentor — analyze code, debug errors,
            track your learning, and grow with adaptive challenges designed just for you.
          </p>
          <div style={{ display: 'flex', gap: 14, justifyContent: 'center', flexWrap: 'wrap' }}>
            <Link to="/register" className="btn-primary" style={{ padding: '14px 28px', fontSize: 15 }}>
              Get Started Free <ArrowRight size={16} />
            </Link>
            <Link to="/login" className="btn-secondary" style={{ padding: '14px 28px', fontSize: 15 }}>
              Sign In <ChevronRight size={16} />
            </Link>
          </div>

          {/* Stats */}
          <div style={{ display: 'flex', gap: 40, justifyContent: 'center', marginTop: 60, flexWrap: 'wrap' }}>
            {stats.map((s) => (
              <div key={s.label} style={{ textAlign: 'center' }}>
                <div style={{ fontFamily: 'var(--font-display)', fontSize: 32, fontWeight: 800, color: 'var(--text-primary)' }}
                  className="gradient-text">{s.value}</div>
                <div style={{ fontSize: 13, color: 'var(--text-muted)', marginTop: 4 }}>{s.label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Features ────────────────────────────────────────────────── */}
      <section style={{ padding: '80px 40px', background: 'var(--bg-secondary)' }}>
        <div style={{ maxWidth: 1200, margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: 56 }}>
            <div className="badge badge-cyan" style={{ marginBottom: 12 }}>Features</div>
            <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 'clamp(28px, 4vw, 42px)', fontWeight: 700, color: 'var(--text-primary)', marginBottom: 12 }}>
              Everything you need to <span className="gradient-text-cyan">level up</span>
            </h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: 16, maxWidth: 500, margin: '0 auto' }}>
              Six powerful modules working together to make you a better programmer.
            </p>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: 24 }}>
            {features.map((f, i) => (
              <div key={f.title} className="glass-card animate-fadeInUp" style={{ padding: 28, animationDelay: `${i * 0.07}s` }}>
                <div style={{
                  width: 48, height: 48, borderRadius: 12,
                  background: `${f.color}20`, border: `1px solid ${f.color}30`,
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  marginBottom: 16,
                }}>
                  <f.icon size={22} color={f.color} />
                </div>
                <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 18, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 10 }}>
                  {f.title}
                </h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.7 }}>{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── How It Works ────────────────────────────────────────────── */}
      <section style={{ padding: '80px 40px' }}>
        <div style={{ maxWidth: 1000, margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: 56 }}>
            <div className="badge badge-success" style={{ marginBottom: 12 }}>How It Works</div>
            <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 'clamp(28px, 4vw, 42px)', fontWeight: 700, color: 'var(--text-primary)' }}>
              Start learning in <span className="gradient-text">4 steps</span>
            </h2>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: 32, position: 'relative' }}>
            {steps.map((step, i) => (
              <div key={step.n} className="animate-fadeInUp" style={{ textAlign: 'center', animationDelay: `${i * 0.1}s` }}>
                <div style={{
                  width: 56, height: 56, borderRadius: '50%',
                  background: 'var(--gradient-primary)',
                  display: 'flex', alignItems: 'center', justifyContent: 'center',
                  margin: '0 auto 16px',
                  fontFamily: 'var(--font-mono)', fontWeight: 700, fontSize: 14, color: '#fff',
                }}>
                  {step.n}
                </div>
                <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 17, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 8 }}>
                  {step.title}
                </h3>
                <p style={{ color: 'var(--text-secondary)', fontSize: 14, lineHeight: 1.6 }}>{step.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── Benefits ────────────────────────────────────────────────── */}
      <section style={{ padding: '80px 40px', background: 'var(--bg-secondary)' }}>
        <div style={{ maxWidth: 1000, margin: '0 auto', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 60, alignItems: 'center' }}>
          <div>
            <div className="badge badge-warning" style={{ marginBottom: 16 }}>Benefits</div>
            <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 'clamp(26px, 4vw, 38px)', fontWeight: 700, color: 'var(--text-primary)', marginBottom: 20 }}>
              Why developers choose <span className="gradient-text">LogiSycript</span>
            </h2>
            <p style={{ color: 'var(--text-secondary)', fontSize: 15, lineHeight: 1.7, marginBottom: 28 }}>
              Built with the Socratic tutoring methodology — we guide you toward solutions,
              not just hand them to you. Learn by doing, improve by understanding.
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
              {[
                'Structured AI responses with code + explanation',
                'Real-time metric scoring on every submission',
                'Auto-generated challenges on weak concepts',
                'Visual analytics to track your growth',
                'Works for students and professionals alike',
                'OAuth login — get started in seconds',
              ].map((b) => (
                <div key={b} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                  <CheckCircle size={16} color="var(--accent-success)" style={{ flexShrink: 0 }} />
                  <span style={{ color: 'var(--text-secondary)', fontSize: 14 }}>{b}</span>
                </div>
              ))}
            </div>
            <Link to="/register" className="btn-primary" style={{ marginTop: 32, display: 'inline-flex' }}>
              Start For Free <ArrowRight size={16} />
            </Link>
          </div>

          {/* Code card preview */}
          <div style={{ position: 'relative' }}>
            <div className="glass-card" style={{ padding: 24 }}>
              <div style={{ display: 'flex', gap: 6, marginBottom: 16 }}>
                {['#ef4444', '#f59e0b', '#10b981'].map((c) => (
                  <div key={c} style={{ width: 10, height: 10, borderRadius: '50%', background: c }} />
                ))}
              </div>
              <div className="code-block" style={{ fontSize: 12, padding: 16 }}>
{`// Bug Vault Analysis Result
{
  "metrics": {
    "correctness":    22,  ✓
    "readability":    20,  ✓
    "maintainability":18,  ✓
    "efficiency":     19,  ✓
    "total_score":    79   🎯
  },
  "weak_concept": "error handling",
  "debugged_code": "// Fixed version...",
  "micro_challenge": null  ✅ Great score!
}`}
              </div>
            </div>
            {/* Floating badge */}
            <div style={{
              position: 'absolute', top: -14, right: -14,
              background: 'var(--gradient-success)',
              color: '#fff', padding: '8px 14px', borderRadius: 999,
              fontSize: 13, fontWeight: 700,
              boxShadow: '0 4px 20px rgba(16,185,129,0.4)',
            }}>
              79/100 ⚡
            </div>
          </div>
        </div>
      </section>

      {/* ── Tech Stack ──────────────────────────────────────────────── */}
      <section style={{ padding: '60px 40px' }}>
        <div style={{ maxWidth: 800, margin: '0 auto', textAlign: 'center' }}>
          <p style={{ color: 'var(--text-muted)', fontSize: 13, textTransform: 'uppercase', letterSpacing: '1px', marginBottom: 24 }}>
            Built with modern technologies
          </p>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12, justifyContent: 'center' }}>
            {techStack.map((t) => (
              <div key={t} className="badge badge-primary" style={{ fontSize: 12, padding: '6px 14px' }}>{t}</div>
            ))}
          </div>
        </div>
      </section>

      {/* ── CTA ─────────────────────────────────────────────────────── */}
      <section style={{ padding: '80px 40px', background: 'var(--bg-secondary)' }}>
        <div style={{
          maxWidth: 700, margin: '0 auto', textAlign: 'center',
          padding: '60px 40px', borderRadius: 24,
          background: 'linear-gradient(135deg, rgba(99,102,241,0.12), rgba(139,92,246,0.12))',
          border: '1px solid rgba(99,102,241,0.2)',
          position: 'relative', overflow: 'hidden',
        }}>
          <div style={{
            position: 'absolute', inset: 0,
            background: 'radial-gradient(ellipse at 50% 0%, rgba(99,102,241,0.1), transparent 60%)',
          }} />
          <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 'clamp(24px, 4vw, 38px)', fontWeight: 700, color: 'var(--text-primary)', marginBottom: 14, position: 'relative' }}>
            Ready to master the <span className="gradient-text">logic of syntax?</span>
          </h2>
          <p style={{ color: 'var(--text-secondary)', fontSize: 16, marginBottom: 32, position: 'relative' }}>
            Join students and professionals using LogiSycript to write better code, faster.
          </p>
          <div style={{ display: 'flex', gap: 14, justifyContent: 'center', flexWrap: 'wrap', position: 'relative' }}>
            <Link to="/register" className="btn-primary" style={{ padding: '14px 32px', fontSize: 15 }}>
              Start Free Today <ArrowRight size={16} />
            </Link>
          </div>
        </div>
      </section>

      {/* ── Footer ──────────────────────────────────────────────────── */}
      <footer style={{ borderTop: '1px solid var(--border-subtle)', padding: '32px 40px' }}>
        <div style={{ maxWidth: 1200, margin: '0 auto', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 16 }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ width: 28, height: 28, borderRadius: 7, background: 'var(--gradient-primary)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Zap size={13} color="#fff" />
            </div>
            <span style={{ fontFamily: 'var(--font-display)', fontWeight: 700, color: 'var(--text-primary)', fontSize: 15 }}>
              LogiSycript
            </span>
          </div>
          <div style={{ color: 'var(--text-muted)', fontSize: 13 }}>
            © 2025 LogiSycript · Master the Logic of Syntax
          </div>
          <div style={{ display: 'flex', gap: 20 }}>
            {['Privacy', 'Terms', 'Contact'].map((l) => (
              <a key={l} href="#" style={{ color: 'var(--text-muted)', fontSize: 13, textDecoration: 'none' }}>{l}</a>
            ))}
          </div>
        </div>
      </footer>
    </div>
  )
}
