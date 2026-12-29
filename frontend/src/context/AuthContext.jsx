
/* eslint-disable react-refresh/only-export-components */
import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import authService from '../services/authService'
import api from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(authService.getUser())
  const [loading, setLoading] = useState(false)

  const logout = useCallback(() => {
    authService.logout()
    setUser(null)
  }, [])

  useEffect(() => {
    if (authService.isAuthenticated()) {
      api.get('/profile')
        .then(res => setUser(res.data))
        .catch(() => logout())
    }
  }, [logout])

  const login = async (data) => {
    setLoading(true)
    try {
      const res = await authService.login(data)
      setUser(res.user)
      return res
    } finally {
      setLoading(false)
    }
  }

  const register = async (data) => {
    setLoading(true)
    try {
      const res = await authService.register(data)
      setUser(res.user)
      return res
    } finally {
      setLoading(false)
    }
  }

  const googleLogin = useCallback(async (code, redirectUri) => {
    setLoading(true)
    try {
      const res = await authService.googleOAuth(code, redirectUri)
      setUser(res.user)
      return res
    } finally {
      setLoading(false)
    }
  }, [])

  const updateUser = (updates) => {
    const updated = { ...user, ...updates }
    setUser(updated)
    localStorage.setItem('ls_user', JSON.stringify(updated))
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        register,
        googleLogin,
        logout,
        updateUser,
        isAuthenticated: !!user,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
