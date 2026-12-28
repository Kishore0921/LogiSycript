import { useEffect, useState } from 'react'
import api from '../services/api'
import { toast } from 'react-hot-toast'
import { CreditCard, CheckCircle } from 'lucide-react'

export default function Pricing() {
  const [sub, setSub] = useState(null)
  const [plans, setPlans] = useState(null)

  useEffect(() => {
    api.get('/billing/subscription').then((r) => setSub(r.data)).catch(() => {})
    api.get('/billing/plans').then((r) => setPlans(r.data)).catch(() => {})
  }, [])

  const upgrade = async (tier) => {
    try {
      const res = await api.post('/billing/create-checkout', { tier })
      if (res.data.checkout_url) window.location.assign(res.data.checkout_url)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Stripe checkout is not configured in this environment.')
    }
  }

  return (
    <div>
      <div className="animate-fadeInUp" style={{ marginBottom: 28 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
          <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(99,102,241,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <CreditCard size={20} color="#818cf8" />
          </div>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 24, fontWeight: 700, color: 'var(--text-primary)' }}>Plans & Subscription</h1>
        </div>
        {sub && (
          <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>
            Current Plan: <strong style={{ textTransform: 'capitalize' }}>{sub.tier}</strong> ({sub.ai_calls_today}/{sub.daily_limit} daily AI calls used)
          </p>
        )}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: 20 }}>
        {[
          { key: 'free', name: 'Free', price: '$0', desc: '20 AI mentor & analysis calls/day, adaptive challenges, analytics.' },
          { key: 'pro', name: 'Pro', price: '$19/mo', desc: '200 AI calls/day, priority multi-LLM routing, full history.' },
          { key: 'institution', name: 'Institution', price: '$99/mo', desc: '10,000 AI calls/day, cohort admin console, CSV exports.' },
        ].map((p) => (
          <div key={p.key} className="glass-card" style={{ padding: 24, display: 'flex', flexDirection: 'column', justifyContent: 'space-between', gap: 16 }}>
            <div>
              <h3 style={{ fontSize: 18, fontWeight: 700, color: 'var(--text-primary)' }}>{p.name}</h3>
              <div style={{ fontSize: 28, fontWeight: 800, color: '#818cf8', margin: '10px 0' }}>{p.price}</div>
              <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.6 }}>{p.desc}</p>
            </div>
            {sub?.tier === p.key ? (
              <span className="badge badge-success" style={{ alignSelf: 'flex-start', display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                <CheckCircle size={12} /> Active Plan
              </span>
            ) : p.key !== 'free' ? (
              <button className="btn-primary" onClick={() => upgrade(p.key)} disabled={!plans?.stripe_configured}>
                {plans?.stripe_configured ? `Upgrade to ${p.name}` : 'Stripe Not Configured'}
              </button>
            ) : null}
          </div>
        ))}
      </div>
    </div>
  )
}
