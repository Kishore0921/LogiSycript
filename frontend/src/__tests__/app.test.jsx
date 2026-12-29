import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'

// Mock Monaco Editor for jsdom
vi.mock('@monaco-editor/react', () => ({
  default: ({ value, onChange }) => (
    <textarea
      data-testid="monaco-mock"
      value={value}
      onChange={(e) => onChange(e.target.value)}
    />
  ),
}))

// Mock API module
vi.mock('../services/api', () => ({
  default: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}))

import api from '../services/api'
import { AuthProvider } from '../context/AuthContext'
import { ThemeProvider } from '../context/ThemeContext'
import LoginPage from '../pages/LoginPage'
import RegisterPage from '../pages/RegisterPage'
import Dashboard from '../pages/Dashboard'
import CodeMentor from '../pages/CodeMentor'
import BugVault from '../pages/BugVault'
import Challenges from '../pages/Challenges'
import Analytics from '../pages/Analytics'
import History from '../pages/History'
import Profile from '../pages/Profile'

function renderWithProviders(ui, initialEntries = ['/']) {
  return render(
    <ThemeProvider>
      <AuthProvider>
        <MemoryRouter initialEntries={initialEntries}>{ui}</MemoryRouter>
      </AuthProvider>
    </ThemeProvider>
  )
}

describe('LogiSycript Frontend Suite', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    localStorage.clear()
  })

  it('validates and submits LoginPage', async () => {
    const user = userEvent.setup()
    api.post.mockResolvedValueOnce({
      data: {
        access_token: 'tok',
        user: { id: 1, name: 'Alice', email: 'alice@example.com', role: 'student', streak: 0 },
      },
    })

    renderWithProviders(
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/dashboard" element={<div>Dashboard Mock</div>} />
      </Routes>,
      ['/login']
    )

    await user.click(screen.getByRole('button', { name: /sign in/i }))
    expect(screen.getByText(/email is required/i)).toBeInTheDocument()

    await user.type(screen.getByLabelText(/email/i), 'alice@example.com')
    await user.type(screen.getByLabelText(/password/i), 'Password123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))

    await waitFor(() => expect(api.post).toHaveBeenCalledWith('/login', { email: 'alice@example.com', password: 'Password123' }))
    expect(await screen.findByText('Dashboard Mock')).toBeInTheDocument()
  })

  it('supports student/professional role selection on RegisterPage', async () => {
    const user = userEvent.setup()
    api.post.mockResolvedValueOnce({
      data: {
        access_token: 'tok',
        user: { id: 2, name: 'Bob', email: 'bob@example.com', role: 'professional', streak: 0 },
      },
    })

    renderWithProviders(
      <Routes>
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/dashboard" element={<div>Dashboard Mock</div>} />
      </Routes>,
      ['/register']
    )

    await user.type(screen.getByLabelText(/full name/i), 'Bob')
    await user.type(screen.getByLabelText(/email/i), 'bob@example.com')
    await user.type(screen.getByLabelText(/password/i), 'Password123')
    await user.click(screen.getByRole('button', { name: /professional/i }))
    await user.click(screen.getByRole('button', { name: /create account/i }))

    await waitFor(() => expect(api.post).toHaveBeenCalledWith('/register', {
      name: 'Bob',
      email: 'bob@example.com',
      password: 'Password123',
      role: 'professional',
    }))
  })

  it('handles CodeMentor success and AI error + retry', async () => {
    const user = userEvent.setup()
    api.post
      .mockRejectedValueOnce({ response: { data: { detail: 'Insufficient provider credits. Check provider account billing.' } } })
      .mockResolvedValueOnce({
        data: {
          id: 1,
          response_type: 'Code It',
          data: {
            explanation: 'Binary search halves the sorted array.',
            example_code: 'def bs(): pass',
            best_practice_solution: 'import bisect',
          },
        },
      })

    renderWithProviders(<CodeMentor />)
    await user.type(screen.getByPlaceholderText(/ask any programming question/i), 'Explain binary search')
    await user.click(screen.getByRole('button', { name: /code it/i }))

    expect(await screen.findByText(/insufficient provider credits/i)).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: /retry/i }))

    expect(await screen.findByText(/binary search halves the sorted array/i)).toBeInTheDocument()
  })

  it('handles BugVault AI error and never renders fake success', async () => {
    const user = userEvent.setup()
    api.post.mockRejectedValueOnce({
      response: { data: { detail: 'Configured AI model is retired or unavailable. Update the model configuration.' } },
    })

    renderWithProviders(<BugVault />)
    const editor = screen.getByTestId('monaco-mock')
    await user.clear(editor)
    await user.type(editor, 'print(1/0)')
    await user.click(screen.getByRole('button', { name: /analyze & debug/i }))

    expect(await screen.findByText(/configured ai model is retired/i)).toBeInTheDocument()
    expect(screen.queryByText(/metric score/i)).not.toBeInTheDocument()
  })

  it('completes end-to-end primary user journey across protected routes', async () => {
    const user = userEvent.setup()
    api.post.mockImplementation((url) => {
      if (url === '/login') {
        return Promise.resolve({
          data: {
            access_token: 'e2e-token',
            user: { id: 1, name: 'E2E User', email: 'e2e@example.com', role: 'student', streak: 1, created_at: '2026-01-01T00:00:00Z' },
          },
        })
      }
      if (url === '/bugvault/analyze') {
        return Promise.resolve({
          data: {
            submission_id: 1,
            analysis_id: 1,
            metrics: { correctness: 12, readability: 12, maintainability: 12, efficiency: 12, total_score: 48, justification: 'Needs work' },
            error_analysis: { syntax_errors: [], logic_errors: ['Zero division'], runtime_risks: [] },
            debugged_code: 'print(1)',
            optimization_suggestions: [],
            complexity: { time: 'O(1)', space: 'O(1)' },
            weak_concept: 'Error Handling',
            overall_feedback: 'Handle edge cases.',
            micro_challenge_generated: true,
            micro_challenge: { id: 99, title: 'Safe Division', difficulty: 'Easy' },
          },
        })
      }
      return Promise.resolve({ data: {} })
    })
    api.get.mockImplementation((url) => {
      if (url === '/profile') return Promise.resolve({ data: { id: 1, name: 'E2E User', email: 'e2e@example.com', role: 'student', streak: 1, created_at: '2026-01-01T00:00:00Z' } })
      if (url === '/dashboard') return Promise.resolve({ data: { stats: { total_questions: 1, total_analyses: 1, avg_score: 48, challenges_completed: 0, streak: 1 }, weekly_activity: [], topic_distribution: [], recent_activity: [] } })
      if (url === '/challenges') return Promise.resolve({ data: [{ id: 99, title: 'Safe Division', description: 'Check zero', difficulty: 'Easy', status: 'Pending', learning_objective: 'Error Handling' }] })
      return Promise.resolve({ data: { items: [], total: 0, page: 1, pages: 1 } })
    })

    // Step 1: Login -> Dashboard
    const { unmount } = renderWithProviders(
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/dashboard" element={<Dashboard />} />
      </Routes>,
      ['/login']
    )
    await user.type(screen.getByLabelText(/email/i), 'e2e@example.com')
    await user.type(screen.getByLabelText(/password/i), 'Password123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    expect(await screen.findByText('48')).toBeInTheDocument()
    unmount()

    // Step 2: BugVault -> triggers micro-challenge
    const { unmount: u2 } = renderWithProviders(<BugVault />)
    const editor = screen.getByTestId('monaco-mock')
    await user.clear(editor)
    await user.type(editor, 'print(1/0)')
    await user.click(screen.getByRole('button', { name: /analyze & debug/i }))
    expect(await screen.findByText(/error handling/i)).toBeInTheDocument()
    u2()

    // Step 3: Challenges list shows unlocked challenge
    renderWithProviders(<Challenges />)
    expect(await screen.findByText('Safe Division')).toBeInTheDocument()
  })

  it('renders Dashboard, Analytics, Challenges, History, and Profile from API', async () => {
    localStorage.setItem('ls_user', JSON.stringify({ id: 1, name: 'Alice', email: 'alice@example.com', role: 'student', created_at: '2026-01-01T00:00:00Z' }))
    api.get.mockImplementation((url) => {
      if (url === '/dashboard') {
        return Promise.resolve({
          data: {
            stats: { total_questions: 3, total_analyses: 2, avg_score: 75, challenges_completed: 1, streak: 2 },
            weekly_activity: [],
            topic_distribution: [],
            recent_activity: [],
          },
        })
      }
      if (url === '/challenges') {
        return Promise.resolve({
          data: [{ id: 10, title: 'Fix Base Case', description: 'Add base case', difficulty: 'Easy', status: 'Pending', learning_objective: 'Recursion' }],
        })
      }
      if (url.startsWith('/analytics')) {
        return Promise.resolve({
          data: { topics_studied: [], mistake_categories: [], improvement_trend: [], weak_concepts: [], strong_concepts: [], streak: 2, recommendations: [] },
        })
      }
      if (url.startsWith('/history')) {
        return Promise.resolve({ data: { items: [], total: 0, page: 1, pages: 1 } })
      }
      return Promise.resolve({ data: {} })
    })

    const { unmount: u1 } = renderWithProviders(<Dashboard />)
    expect(await screen.findByText('3')).toBeInTheDocument()
    u1()

    const { unmount: u2 } = renderWithProviders(<Challenges />)
    expect(await screen.findByText('Fix Base Case')).toBeInTheDocument()
    u2()

    const { unmount: u3 } = renderWithProviders(<Analytics />)
    expect(await screen.findByText(/no analytics yet/i)).toBeInTheDocument()
    u3()

    const { unmount: u4 } = renderWithProviders(<History />)
    expect(await screen.findByText(/no results found/i)).toBeInTheDocument()
    u4()

    renderWithProviders(<Profile />)
    expect(screen.getByDisplayValue('Alice')).toBeInTheDocument()
  })
})
