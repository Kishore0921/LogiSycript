# LogiSycript — Repository Audit & Implementation Plan

**Audit Date:** 2026-12-28  
**Auditor:** Senior Full-Stack & Architecture Review  
**Repository:** `d:\LogiSycript`

---

## 1. Executive Summary

LogiSycript ("Master the Logic of Syntax") is an existing MVP featuring a **FastAPI + SQLAlchemy** backend and a **React 19 + Vite 8 + Tailwind CSS v4** frontend. The core user flows (registration/login, Code Mentor, Bug Vault, Dashboard, Analytics, History, Profile) are partially implemented and connected, while several production-readiness, security, database migration, testing, and advanced platform features are incomplete, inconsistent, or missing.

---

## 2. Existing Architecture & Implementation Status

### Backend (`backend/`)
| Module | Current State | Status |
|---|---|---|
| `app/main.py` | FastAPI app with CORS, `@app.on_event("startup")` calling `init_db()`, 8 routers | Working (needs lifespan, security headers, rate limiting, error sanitization, readiness check) |
| `app/core/config.py` | Pydantic `BaseSettings` with deprecated class `Config` | Working (needs `ConfigDict`, production validation, CORS/rate-limit settings) |
| `app/core/security.py` | Bcrypt (rounds=12) + HS256 JWT using `datetime.utcnow()` | Needs `datetime.now(timezone.utc)`, refresh token rotation, logout/revocation |
| `app/db/database.py` | Sync SQLAlchemy engine (`sqlite:///./logisycript.db` default) | Needs Alembic migrations, PostgreSQL pooling, SQLite dev/test support |
| `app/db/models.py` | 14 SQLAlchemy models (`User`, `Question`, `Submission`, `Analysis`, `Challenge`, `Bug`, `ExecutionResult`, `BadgeXPLog`, `Notification`, `Subscription`, `CodeEmbedding`, `CollabSession`, `Institution`, `AuditLog`) | Partial: `Challenge` lacks `analysis_id` FK & `language`; `AuditLog.id` uses `BigInteger` which breaks autoincrement on SQLite |
| `app/api/routes/auth.py` | `/register`, `/login`, `/oauth/google`, `/oauth/github` (with local mock fallback) | Missing `/logout`, `/refresh`, OAuth `state` validation, password strength validation |
| `app/api/routes/mentor.py` | `/mentor/codeit`, `/mentor/learn` | Missing language parameter, conversation context, retry/structured validation |
| `app/api/routes/bugvault.py` | `/bugvault/analyze`, `/bugvault/learn` | Trusts AI `total_score` directly; doesn't link `Challenge` to `Analysis`; doesn't persist `Bug` rows; doesn't integrate execution results |
| `app/api/routes/challenges.py` | `GET /challenges`, `POST /challenges/submit`, `POST /challenges/complete` | Missing detail endpoint, filtering, duplicate prevention, anti-farming checks |
| `app/api/routes/dashboard.py` | `GET /dashboard` | Missing `total_challenges`, `pending_challenges` |
| `app/api/routes/analytics.py` | `GET /analytics` | Missing date filters, monthly activity, `total_challenges`/`completion_rate` |
| `app/api/routes/history.py` | `GET /history/questions`, `GET /history/analyses` | Missing detail endpoints, delete endpoints, sorting |
| `app/api/routes/profile.py` | `GET /profile`, `PUT /profile`, `PUT /profile/password` | Missing role update / account deletion / connected providers info |
| `app/services/ai_service.py` | Multi-LLM (`nvidia`, `openai`, `gemini`) with retry | Missing Anthropic Claude, Pydantic response validation, latency tracking, health reporting, prompt injection tags |
| `backend/tests/test_api.py` | 4 basic smoke tests | Insufficient coverage; no mocked AI tests, no isolation/authz tests |

### Frontend (`frontend/`)
| Module | Current State | Status |
|---|---|---|
| `src/App.jsx` | Routes for `/`, `/login`, `/register`, `/dashboard`, `/mentor`, `/bugvault`, `/analytics`, `/history`, `/profile` | Missing `/challenges`, `/challenges/:id`, `/settings`, and modular feature routes |
| `src/context/AuthContext.jsx` | Auth state with `localStorage` | ESLint errors (`logout` used before declaration, `react-refresh/only-export-components`) |
| `src/pages/Profile.jsx` | `handlePasswordChange` defined but unused; UI shows "Forgot Password" message for a non-existent feature | Broken/incomplete UX |
| `src/pages/History.jsx` | Basic paginated list | Missing detail view, filters, sorting, delete; ESLint `set-state-in-effect` error |
| `src/pages/CodeMentor.jsx` | Basic Mode A/B UI | Missing copy-code button, retry button, language selector, session history |
| `src/pages/BugVault.jsx` | Monaco editor + score ring + collapsible sections | Missing copy-code, static vs execution distinction; ESLint unused vars |
| `src/pages/Dashboard.jsx` & `Analytics.jsx` | Recharts visualizations | ESLint unused imports; Analytics missing date filters |
| ESLint | **29 errors, 1 warning** | Failing lint check |

### Infrastructure & Repository Hygiene
1. **Tracked Secrets**: `.env` is currently tracked in Git (`57b5fd9 Initial clean commit`) and `.gitignore` is minimal (9 lines). `__pycache__/*.pyc` files are also tracked in Git.
2. **Docker**: `docker-compose.yml` exists but sets `DATABASE_URL=sqlite+aiosqlite:///./logisycript.db` on `backend` even though `postgres` is defined, `postgres` is not in `backend.depends_on`, `backend` has no healthcheck, `frontend/Dockerfile` runs Vite dev server instead of a production multi-stage Nginx build, and `.dockerignore` is missing.
3. **Alembic**: `alembic` is in `requirements.txt`, but `alembic.ini` and `alembic/` directory do not exist.
4. **CI/CD**: No `.github/workflows/` exists.

---

## 3. Implementation Decisions

1. **Database**: Keep synchronous SQLAlchemy 2.0 (`Session` / `SessionLocal`) for stability with existing routes and SQLite dev/test compatibility, while adding `psycopg2-binary` connection pooling for PostgreSQL in production and full **Alembic** migrations (`alembic/`). Fix `AuditLog.id` to `Integer` so both SQLite and PostgreSQL autoincrement work seamlessly.
2. **AI Service**: Standardize `ai_service.py` with a common provider adapter pattern supporting **OpenAI**, **Google Gemini**, **Anthropic Claude**, and **NVIDIA NIM**, with Pydantic schema validation, latency tracking, timeout management, prompt-injection `<user_code>` delimiters, and provider health reporting.
3. **Backend Scoring Integrity**: In `bugvault.py`, clamp each dimension (`correctness`, `readability`, `maintainability`, `efficiency`) to `[0, 25]` and compute `total_score` deterministically on the backend.
4. **Modular Advanced Features**: Implement Gamification, Collaboration (WebSocket), Notifications, Billing (Stripe + HMAC webhook), Institution Admin, GitHub PR Bot (HMAC webhook), RAG Personalization (Chroma + local TF-IDF fallback), Isolated Code Execution (Judge0 / isolated subprocess worker with strict resource limits), and VS Code Extension scaffold as clean, optional, configurable modules.
5. **Security & Hygiene**: Remove `.env` and `*.pyc` from Git tracking (`git rm --cached`), create comprehensive `.gitignore` and `.dockerignore`, enforce production secret/CORS/debug guards, add security headers & rate limiting, and document secret rotation.
