
import { useEffect, useRef } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { toast } from 'react-hot-toast'
import { useAuth } from '../context/AuthContext'

export default function GoogleCallback() {
    const [searchParams] = useSearchParams()
    const navigate = useNavigate()
    const { googleLogin } = useAuth()
    const processed = useRef(false)

    useEffect(() => {
        if (processed.current) return
        processed.current = true

        const code = searchParams.get('code')
        const error = searchParams.get('error')

        const completeLogin = async () => {
            if (error || !code) {
                toast.error('Google authentication was cancelled or failed.')
                navigate('/login', { replace: true })
                return
            }

            try {
                await googleLogin(code, `${window.location.origin}/auth/google/callback`)
                toast.success('Google login successful!')
                navigate('/dashboard', { replace: true })
            } catch (err) {
                const message =
                    err.response?.data?.detail ||
                    'Google login failed. Please try again.'

                toast.error(message)
                navigate('/login', { replace: true })
            }
        }

        completeLogin()
    }, [searchParams, navigate, googleLogin])

    return (
        <div
            style={{
                minHeight: '100vh',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                background: 'var(--bg-primary)',
                color: 'var(--text-primary)',
                flexDirection: 'column',
                gap: 16,
            }}
        >
            <div className="spinner" />
            <p>Completing Google sign-in...</p>
        </div>
    )
}
