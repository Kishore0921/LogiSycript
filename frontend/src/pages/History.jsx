import { useCallback, useEffect, useState } from 'react'
import api from '../services/api'
import { toast } from 'react-hot-toast'
import {
  History as HistoryIcon, Search, Brain, Bug, ChevronLeft, ChevronRight, Trash2, Eye, X
} from 'lucide-react'

export default function History() {
  const [activeTab, setActiveTab] = useState('questions')
  const [data, setData] = useState({ items: [], total: 0, page: 1, pages: 1 })
  const [loading, setLoading] = useState(false)
  const [search, setSearch] = useState('')
  const [submittedSearch, setSubmittedSearch] = useState('')
  const [sortOrder, setSortOrder] = useState('desc')
  const [page, setPage] = useState(1)
  const [detail, setDetail] = useState(null)

  const fetchHistory = useCallback(async (tab, p, q, order) => {
    setLoading(true)
    try {
      const endpoint = tab === 'questions' ? '/history/questions' : '/history/analyses'
      const res = await api.get(endpoint, {
        params: { page: p, per_page: 10, search: q, sort_order: order }
      })
      setData(res.data)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let active = true
    const endpoint = activeTab === 'questions' ? '/history/questions' : '/history/analyses'
    api.get(endpoint, {
      params: { page, per_page: 10, search: submittedSearch, sort_order: sortOrder }
    })
      .then((res) => { if (active) setData(res.data) })
      .catch(console.error)
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [activeTab, page, submittedSearch, sortOrder])

  const handleSearch = (e) => {
    e.preventDefault()
    setPage(1)
    setSubmittedSearch(search)
  }

  const openDetail = async (item) => {
    try {
      const endpoint = activeTab === 'questions'
        ? `/history/questions/${item.id}`
        : `/history/analyses/${item.id}`
      const res = await api.get(endpoint)
      setDetail({ type: activeTab, data: res.data })
    } catch {
      toast.error('Failed to load details')
    }
  }

  const handleDelete = async (id) => {
    try {
      const endpoint = activeTab === 'questions'
        ? `/history/questions/${id}`
        : `/history/analyses/${id}`
      await api.delete(endpoint)
      toast.success('Deleted')
      fetchHistory(activeTab, page, submittedSearch, sortOrder)
    } catch {
      toast.error('Delete failed')
    }
  }

  return (
    <div>
      {/* Header */}
      <div className="animate-fadeInUp" style={{ marginBottom: 28 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
          <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(99,102,241,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <HistoryIcon size={20} color="#818cf8" />
          </div>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 24, fontWeight: 700, color: 'var(--text-primary)' }}>History</h1>
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>Review, inspect, and manage your past questions and code analyses.</p>
      </div>

      <div className="glass-card animate-fadeInUp stagger-1" style={{ padding: 24 }}>
        {/* Controls */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20, flexWrap: 'wrap', gap: 16 }}>
          <div style={{ display: 'flex', gap: 8, background: 'var(--bg-primary)', padding: 4, borderRadius: 10, border: '1px solid var(--border-glass)' }}>
            {[
              { id: 'questions', label: 'Mentor Questions', icon: Brain },
              { id: 'analyses', label: 'Bug Vault Analyses', icon: Bug }
            ].map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                onClick={() => { setActiveTab(id); setPage(1); setSearch(''); setSubmittedSearch('') }}
                style={{
                  display: 'flex', alignItems: 'center', gap: 8,
                  padding: '8px 16px', borderRadius: 8, cursor: 'pointer',
                  border: 'none', fontSize: 13, fontWeight: 600, transition: 'all 0.2s',
                  background: activeTab === id ? 'var(--bg-glass)' : 'transparent',
                  color: activeTab === id ? 'var(--text-primary)' : 'var(--text-muted)'
                }}
              >
                <Icon size={14} color={activeTab === id ? (id === 'questions' ? '#818cf8' : '#22d3ee') : 'currentColor'} />
                {label}
              </button>
            ))}
          </div>

          <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', alignItems: 'center' }}>
            <select
              className="input"
              style={{ width: 140, height: 36, fontSize: 13, padding: '0 10px' }}
              value={sortOrder}
              onChange={(e) => setSortOrder(e.target.value)}
            >
              <option value="desc">Newest First</option>
              <option value="asc">Oldest First</option>
            </select>

            <form onSubmit={handleSearch} style={{ display: 'flex', gap: 10, minWidth: 260 }}>
              <div style={{ position: 'relative', flex: 1 }}>
                <Search size={14} style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
                <input
                  type="text"
                  className="input"
                  style={{ paddingLeft: 34, height: 36, fontSize: 13 }}
                  placeholder={`Search ${activeTab}...`}
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
              </div>
              <button type="submit" className="btn-secondary" style={{ padding: '0 16px', height: 36 }}>
                Search
              </button>
            </form>
          </div>
        </div>

        {/* List */}
        {loading ? (
          <div style={{ padding: 60, textAlign: 'center' }}>
            <span className="spinner" style={{ width: 24, height: 24, margin: '0 auto' }} />
          </div>
        ) : data.items.length === 0 ? (
          <div style={{ padding: 60, textAlign: 'center', color: 'var(--text-muted)', fontSize: 14 }}>
            No results found.
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            {data.items.map((item) => (
              <div key={item.id} style={{ padding: '16px 20px', background: 'var(--bg-glass)', borderRadius: 10, border: '1px solid var(--border-subtle)', display: 'flex', flexDirection: 'column', gap: 10 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 12 }}>
                  <div style={{ flex: 1 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 6, flexWrap: 'wrap' }}>
                      {activeTab === 'questions' ? (
                        <>
                          <span className={`badge ${item.response_type === 'Code It' ? 'badge-primary' : 'badge-success'}`}>
                            {item.response_type}
                          </span>
                          <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>{new Date(item.created_at).toLocaleString()}</span>
                        </>
                      ) : (
                        <>
                          <span className="badge badge-cyan">{item.language}</span>
                          <span className={`badge ${item.total_score >= 80 ? 'badge-success' : item.total_score >= 60 ? 'badge-primary' : item.total_score >= 40 ? 'badge-warning' : 'badge-danger'}`}>
                            Score: {Math.round(item.total_score)}
                          </span>
                          <span style={{ fontSize: 12, color: 'var(--text-muted)' }}>{new Date(item.created_at).toLocaleString()}</span>
                        </>
                      )}
                    </div>
                    {activeTab === 'questions' ? (
                      <p style={{ fontSize: 14, color: 'var(--text-primary)', fontWeight: 500, lineHeight: 1.5 }}>
                        {item.question}
                      </p>
                    ) : (
                      <pre style={{ margin: 0, fontSize: 12, color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', background: 'var(--bg-primary)', padding: '8px 12px', borderRadius: 6 }}>
                        {item.code_preview}
                      </pre>
                    )}
                  </div>
                  <div style={{ display: 'flex', gap: 6 }}>
                    <button className="btn-icon" title="View details" onClick={() => openDetail(item)}>
                      <Eye size={15} />
                    </button>
                    <button className="btn-icon" title="Delete" onClick={() => handleDelete(item.id)}>
                      <Trash2 size={15} color="#ef4444" />
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Pagination */}
        {data.pages > 1 && (
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 24, paddingTop: 16, borderTop: '1px solid var(--border-subtle)' }}>
            <span style={{ fontSize: 13, color: 'var(--text-muted)' }}>
              Showing {((page - 1) * 10) + 1} - {Math.min(page * 10, data.total)} of {data.total}
            </span>
            <div style={{ display: 'flex', gap: 8 }}>
              <button className="btn-icon" disabled={page === 1} onClick={() => setPage(p => Math.max(1, p - 1))}>
                <ChevronLeft size={16} />
              </button>
              <button className="btn-icon" disabled={page === data.pages} onClick={() => setPage(p => Math.min(data.pages, p + 1))}>
                <ChevronRight size={16} />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Detail Modal */}
      {detail && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.65)', zIndex: 200, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 20 }}>
          <div className="glass-card" style={{ width: '100%', maxWidth: 720, maxHeight: '85vh', overflowY: 'auto', padding: 24 }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
              <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 18, fontWeight: 700, color: 'var(--text-primary)' }}>
                {detail.type === 'questions' ? 'Question Details' : 'Analysis Details'}
              </h3>
              <button className="btn-icon" onClick={() => setDetail(null)}><X size={16} /></button>
            </div>
            <pre className="code-block" style={{ whiteSpace: 'pre-wrap', fontSize: 13 }}>
              {JSON.stringify(detail.data, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  )
}
