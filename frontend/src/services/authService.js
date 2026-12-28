import api from './api'

export const authService = {
  async register(data) {
    const res = await api.post('/register', data)
    _saveSession(res.data)
    return res.data
  },

  async login(data) {
    const res = await api.post('/login', data)
    _saveSession(res.data)
    return res.data
  },

  async googleOAuth(code, redirectUri) {
    const res = await api.post('/oauth/google', { code, redirect_uri: redirectUri })
    _saveSession(res.data)
    return res.data
  },

  async githubOAuth(code) {
    const res = await api.post('/oauth/github', { code })
    _saveSession(res.data)
    return res.data
  },

  logout() {
    const refreshToken = localStorage.getItem('ls_refresh_token')
    if (refreshToken) {
      api.post('/logout', { refresh_token: refreshToken }).catch(() => {})
    }
    localStorage.removeItem('ls_token')
    localStorage.removeItem('ls_refresh_token')
    localStorage.removeItem('ls_user')
  },

  getToken() {
    return localStorage.getItem('ls_token')
  },

  getUser() {
    const raw = localStorage.getItem('ls_user')
    try { return raw ? JSON.parse(raw) : null }
    catch { return null }
  },

  isAuthenticated() {
    return !!localStorage.getItem('ls_token')
  },
}

function _saveSession({ access_token, refresh_token, user }) {
  localStorage.setItem('ls_token', access_token)
  if (refresh_token) {
    localStorage.setItem('ls_refresh_token', refresh_token)
  }
  localStorage.setItem('ls_user', JSON.stringify(user))
}

export default authService
