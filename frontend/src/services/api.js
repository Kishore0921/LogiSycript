import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' },
  timeout: 60000,
})

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('ls_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Handle 401 globally (attempt refresh once if refresh_token exists)
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    if (error.response?.status === 401 && !originalRequest?._retry) {
      const refreshToken = localStorage.getItem('ls_refresh_token')
      if (refreshToken && !originalRequest?.url?.includes('/refresh') && !originalRequest?.url?.includes('/login')) {
        originalRequest._retry = true
        try {
          const res = await axios.post(
            `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/refresh`,
            { refresh_token: refreshToken }
          )
          localStorage.setItem('ls_token', res.data.access_token)
          if (res.data.refresh_token) {
            localStorage.setItem('ls_refresh_token', res.data.refresh_token)
          }
          originalRequest.headers.Authorization = `Bearer ${res.data.access_token}`
          return api(originalRequest)
        } catch {
          // Fall through to logout redirect
        }
      }
      localStorage.removeItem('ls_token')
      localStorage.removeItem('ls_refresh_token')
      localStorage.removeItem('ls_user')
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export default api
