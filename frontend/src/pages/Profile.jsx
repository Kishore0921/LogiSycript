import { useState } from 'react'
import { useAuth } from '../context/AuthContext'
import api from '../services/api'
import { toast } from 'react-hot-toast'
import { User as UserIcon, Mail, Briefcase, GraduationCap, Calendar, Save, KeyRound, ShieldAlert, Trash2 } from 'lucide-react'

export default function Profile() {
  const { user, updateUser, logout } = useAuth()

  const [profileForm, setProfileForm] = useState({ name: user?.name || '', role: user?.role || 'student' })
  const [pwdForm, setPwdForm] = useState({ current_password: '', new_password: '', confirm: '' })
  const [loading, setLoading] = useState(false)
  const [pwdLoading, setPwdLoading] = useState(false)

  const isOAuth = !!user?.oauth_provider

  const handleProfileUpdate = async (e) => {
    e.preventDefault()
    if (!profileForm.name.trim()) return toast.error('Name cannot be empty')

    setLoading(true)
    try {
      const payload = { name: profileForm.name }
      if (profileForm.role === 'student' || profileForm.role === 'professional') {
        payload.role = profileForm.role
      }
      const res = await api.put('/profile', payload)
      updateUser(res.data)
      toast.success('Profile updated successfully')
    } catch {
      toast.error('Failed to update profile')
    } finally {
      setLoading(false)
    }
  }

  const handlePasswordChange = async (e) => {
    e.preventDefault()
    if (pwdForm.new_password.length < 8) return toast.error('New password must be at least 8 characters')
    if (pwdForm.new_password !== pwdForm.confirm) return toast.error('Passwords do not match')

    setPwdLoading(true)
    try {
      await api.put('/profile/password', {
        current_password: pwdForm.current_password,
        new_password: pwdForm.new_password
      })
      toast.success('Password changed successfully')
      setPwdForm({ current_password: '', new_password: '', confirm: '' })
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Failed to change password')
    } finally {
      setPwdLoading(false)
    }
  }

  const handleDeleteAccount = async () => {
    if (!window.confirm('Are you sure you want to permanently delete your account? This cannot be undone.')) return
    try {
      await api.delete('/profile')
      toast.success('Account deleted')
      logout()
    } catch {
      toast.error('Failed to delete account')
    }
  }

  return (
    <div style={{ maxWidth: 800 }}>
      {/* Header */}
      <div className="animate-fadeInUp" style={{ marginBottom: 28 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
          <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(236,72,153,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <UserIcon size={20} color="#f472b6" />
          </div>
          <h1 style={{ fontFamily: 'var(--font-display)', fontSize: 24, fontWeight: 700, color: 'var(--text-primary)' }}>Profile</h1>
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: 14 }}>Manage your account settings, password, and connected providers.</p>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
        {/* User Card */}
        <div className="glass-card animate-fadeInUp stagger-1" style={{ padding: 24, display: 'flex', gap: 20, alignItems: 'center' }}>
          {user?.avatar_url ? (
            <img src={user.avatar_url} alt="Avatar" style={{ width: 80, height: 80, borderRadius: '50%', objectFit: 'cover', border: '2px solid var(--border-glass)' }} />
          ) : (
            <div style={{ width: 80, height: 80, borderRadius: '50%', background: 'var(--gradient-primary)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 32, fontWeight: 700, color: '#fff', boxShadow: 'var(--shadow-glow)' }}>
              {user?.name?.[0]?.toUpperCase()}
            </div>
          )}
          <div>
            <h2 style={{ fontFamily: 'var(--font-display)', fontSize: 20, fontWeight: 700, color: 'var(--text-primary)', marginBottom: 6 }}>{user?.name}</h2>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 12 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 13, color: 'var(--text-secondary)' }}>
                <Mail size={14} color="var(--text-muted)" /> {user?.email}
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 13, color: 'var(--text-secondary)' }}>
                {user?.role === 'student' ? <GraduationCap size={14} color="var(--text-muted)" /> : <Briefcase size={14} color="var(--text-muted)" />}
                <span style={{ textTransform: 'capitalize' }}>{user?.role}</span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 13, color: 'var(--text-secondary)' }}>
                <Calendar size={14} color="var(--text-muted)" /> Joined {new Date(user?.created_at).toLocaleDateString()}
              </div>
            </div>
            {isOAuth && (
              <div style={{ marginTop: 12 }}>
                <span className="badge badge-primary">Signed in via {user.oauth_provider}</span>
              </div>
            )}
          </div>
        </div>

        {/* Update Profile Form */}
        <div className="glass-card animate-fadeInUp stagger-2" style={{ padding: 24 }}>
          <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 16, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 20 }}>Personal Information</h3>
          <form onSubmit={handleProfileUpdate} style={{ maxWidth: 420, display: 'flex', flexDirection: 'column', gap: 16 }}>
            <div>
              <label className="label">Full Name</label>
              <input type="text" className="input" value={profileForm.name} onChange={e => setProfileForm({ ...profileForm, name: e.target.value })} />
            </div>
            <div>
              <label className="label">Email Address</label>
              <input type="text" className="input" value={user?.email || ''} disabled style={{ opacity: 0.5, cursor: 'not-allowed' }} />
              <p style={{ fontSize: 12, color: 'var(--text-muted)', marginTop: 6 }}>Email cannot be changed.</p>
            </div>
            {(user?.role === 'student' || user?.role === 'professional') && (
              <div>
                <label className="label">Category</label>
                <select className="input" value={profileForm.role} onChange={e => setProfileForm({ ...profileForm, role: e.target.value })}>
                  <option value="student">Student</option>
                  <option value="professional">Professional</option>
                </select>
              </div>
            )}
            <button type="submit" className="btn-primary" disabled={loading || (profileForm.name === user?.name && profileForm.role === user?.role)} style={{ alignSelf: 'flex-start', marginTop: 8 }}>
              {loading ? <span className="spinner" style={{ width: 14, height: 14 }} /> : <Save size={14} />}
              Save Changes
            </button>
          </form>
        </div>

        {/* Change Password */}
        {!isOAuth ? (
          <div className="glass-card animate-fadeInUp stagger-3" style={{ padding: 24 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 16 }}>
              <KeyRound size={18} color="#818cf8" />
              <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 16, fontWeight: 600, color: 'var(--text-primary)' }}>Change Password</h3>
            </div>
            <form onSubmit={handlePasswordChange} style={{ maxWidth: 420, display: 'flex', flexDirection: 'column', gap: 14 }}>
              <div>
                <label className="label">Current Password</label>
                <input type="password" className="input" value={pwdForm.current_password} onChange={e => setPwdForm({ ...pwdForm, current_password: e.target.value })} required />
              </div>
              <div>
                <label className="label">New Password</label>
                <input type="password" className="input" value={pwdForm.new_password} onChange={e => setPwdForm({ ...pwdForm, new_password: e.target.value })} required />
              </div>
              <div>
                <label className="label">Confirm New Password</label>
                <input type="password" className="input" value={pwdForm.confirm} onChange={e => setPwdForm({ ...pwdForm, confirm: e.target.value })} required />
              </div>
              <button type="submit" className="btn-secondary" disabled={pwdLoading} style={{ alignSelf: 'flex-start' }}>
                {pwdLoading ? <span className="spinner" style={{ width: 14, height: 14 }} /> : <KeyRound size={14} />}
                Update Password
              </button>
            </form>
          </div>
        ) : (
          <div className="glass-card animate-fadeInUp stagger-3" style={{ padding: 24, display: 'flex', alignItems: 'flex-start', gap: 12, background: 'rgba(59,130,246,0.05)' }}>
            <ShieldAlert size={20} color="#3b82f6" style={{ marginTop: 2 }} />
            <div>
              <h3 style={{ fontSize: 14, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>Password Managed by Provider</h3>
              <p style={{ fontSize: 13, color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                You signed in using an external provider ({user.oauth_provider}). Manage your password and security settings directly through them.
              </p>
            </div>
          </div>
        )}

        {/* Danger Zone */}
        <div className="glass-card" style={{ padding: 24, borderColor: 'rgba(239,68,68,0.3)' }}>
          <h3 style={{ fontFamily: 'var(--font-display)', fontSize: 16, fontWeight: 600, color: '#ef4444', marginBottom: 8 }}>Danger Zone</h3>
          <p style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 16 }}>
            Permanently delete your account and all associated submissions, analyses, and challenges.
          </p>
          <button type="button" onClick={handleDeleteAccount} className="btn-secondary" style={{ borderColor: 'rgba(239,68,68,0.5)', color: '#ef4444' }}>
            <Trash2 size={14} /> Delete Account
          </button>
        </div>
      </div>
    </div>
  )
}
