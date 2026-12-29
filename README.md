# LogiSycript — Master the Logic of Syntax

> **AI-Powered Coding Mentor, Static Code Analysis, and Personalized Programming Learning Platform.**

LogiSycript helps **Students** and **Professionals** understand programming concepts, debug code, track quantitative quality metrics, and practice weak areas through adaptive micro-challenges.

---

## 1. Project Overview

Many learners struggle not just with syntax, but with understanding *why* their code fails, how to structure maintainable solutions, and which underlying concepts need reinforcement. LogiSycript unifies:

- **Socratic AI Code Mentor** (`Code It` & `Learn` modes)
- **Bug Vault** static code analysis with deterministic backend-enforced **Metric Score (0–100)**
- **Adaptive Micro-Challenges** automatically generated whenever a Bug Vault score is **≤ 65**
- **Learning Analytics & History** backed by real database records

---

## 2. Key Features

- **Authentication & User Roles**: Email/password registration and login, JWT access tokens with refresh token rotation and revocation (`/logout`, `/refresh`), bcrypt password hashing (cost 12), Google & GitHub OAuth2 (with configurable local dev mock fallback), and `student` / `professional` / `institution_admin` roles.
- **Personalized Dashboard**: Live database-backed overview of questions asked, code analyses, average Metric Score, total/completed/pending challenges, learning streak, weekly activity chart, and weak concept distribution.
- **Code Mentor**:
  - **Code It**: Problem understanding, logical approach, step-by-step explanation, algorithm, code implementation, complexity analysis, and alternative approaches.
  - **Learn**: Concept introduction, definition, explanation, key terminology, code implementation, walkthrough, common mistakes, practical applications, and knowledge-check questions.
- **Bug Vault**: Monaco Editor code input, static AI analysis across **Correctness (25)**, **Readability (25)**, **Maintainability (25)**, and **Efficiency (25)**, backend-clamped `total_score`, normalized `Bug` records, debugged code, optimization suggestions, and "Learn from Errors".
- **Adaptive Micro-Challenges**: Automatically generated when `total_score <= 65`, linked to the originating analysis, filterable by status/difficulty, solvable in a dedicated Monaco Editor workspace (`Challenges` & `ChallengeDetail`), with idempotent XP/streak rewards.
- **Learning Analytics**: Recharts visualizations for languages/topics studied, mistake categories, weekly improvement trend, weak/strong concepts, date-window filtering (`?days=7|30|90`), and personalized recommendations.
- **History & Profile**: Searchable, sortable, paginated history for Mentor Questions and Bug Vault Analyses with detail views and deletion; Profile management with password updates, connected providers, and account deletion.
- **Modular Platform Extensions**:
  - Multi-LLM Orchestration (`NVIDIA NIM`, `OpenAI`, `Anthropic Claude`, `Google Gemini`) with automatic fallback, schema validation, and `/ai/health` reporting.
  - User-isolated RAG personalization (`rag_service.py`) with zero-dependency local similarity fallback.
  - Isolated external code execution adapter (`Judge0 CE` via `/execute`) — never executes submitted code inside the FastAPI process.
  - Gamification (`/gamification/profile`, `/leaderboard`, `/badges`), In-app Notifications (`/notifications`), Real-time Collaboration rooms (`/collab/sessions`, `/ws/collab/{code}`), Stripe Billing webhooks (`/billing/webhook`), Institution Admin console (`/institution/*`), and GitHub PR webhook verification (`/github/webhook`).

---

## 3. Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 19, Vite 8, Tailwind CSS v4, React Router DOM 7, Axios, Monaco Editor, Recharts, Lucide React, Framer Motion |
| **Backend** | Python 3.12+, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2, python-jose (JWT), bcrypt, slowapi |
| **Database & Cache** | PostgreSQL 16 (production), SQLite (local dev/testing), Redis 7 |
| **AI Providers** | OpenAI, Google Gemini, Anthropic Claude, NVIDIA NIM |
| **Infrastructure** | Docker, Docker Compose, Nginx, GitHub Actions |

---

## 4. System Architecture

```mermaid
flowchart LR
  U[Browser / React SPA] -->|HTTPS / REST & WS| B[FastAPI Backend]
  B --> DB[(PostgreSQL / SQLite)]
  B --> R[(Redis)]
  B -->|Multi-LLM Adapter| AI[OpenAI / Gemini / Claude / NVIDIA]
  B -->|Isolated Execution| J0[Judge0 CE API]
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed component diagrams and data flows.

---

## 5. Repository Structure

```text
LogiSycript/
├── .github/workflows/ci.yml    # GitHub Actions CI pipeline
├── backend/
│   ├── alembic/                # Database migrations
│   ├── app/
│   │   ├── api/routes/         # FastAPI route handlers
│   │   ├── core/               # Config & security utilities
│   │   ├── db/                 # SQLAlchemy engine & models
│   │   ├── middleware/         # Security headers & rate limiting
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   ├── services/           # AI, RAG, Execution, Gamification, Audit
│   │   └── main.py             # FastAPI application entrypoint
│   ├── tests/                  # Pytest automated test suite
│   ├── alembic.ini
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/         # Layout & NotificationBell
│   │   ├── context/            # AuthContext & ThemeContext
│   │   ├── pages/              # Dashboard, Mentor, BugVault, Challenges, etc.
│   │   └── services/           # Axios client & authService
│   ├── Dockerfile              # Multi-stage Node -> Nginx build
│   ├── nginx.conf
│   └── package.json
├── docker-compose.yml          # Standard full-stack Compose
├── docker-compose.prod.yml     # Production Compose overrides
├── .env.example                # Documented environment variables
├── .gitignore
├── .dockerignore
├── PROJECT_AUDIT.md
├── ARCHITECTURE.md
├── DEPLOYMENT.md
├── SECURITY.md
├── CONTRIBUTING.md
└── CHANGELOG.md
```

---

## 6. Prerequisites

- **Git**
- **Docker & Docker Compose** (for containerized runs)
- **Python 3.12+** (or 3.10+) & **Node.js 20+** / **npm** (for local non-Docker development)

---

## 7. Environment Setup

1. Copy the template:
   ```bash
   cp .env.example .env
   ```
2. Set a strong `SECRET_KEY` (required in production):
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
3. Configure at least one AI provider key (`NVIDIA_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or `GEMINI_API_KEY`) and set `AI_PROVIDER`.
4. Optional integrations (`GOOGLE_CLIENT_ID`, `GITHUB_CLIENT_ID`, `STRIPE_*`, `JUDGE0_API_KEY`, `SENDGRID_API_KEY`) can be left blank; the app starts cleanly without them.

---

## 8. How to Run the Project

### Option A: Run Using Docker (Recommended)

```bash
# 1. Clone and enter directory
git clone <your-repo-url>
cd LogiSycript

# 2. Configure environment
cp .env.example .env
# Edit .env and add at least one AI API key + strong SECRET_KEY

# 3. Build and start all services (PostgreSQL, Redis, Backend, Frontend)
docker compose build
docker compose up -d

# 4. Check service health
docker compose ps
docker compose logs -f backend
```

- **Frontend**: `http://localhost:5173`
- **Backend API**: `http://localhost:8000`
- **Swagger UI** (non-production): `http://localhost:8000/docs`
- **Stop services**: `docker compose down`
- **Restart services**: `docker compose restart`

> Database migrations (`alembic upgrade head`) run automatically when the backend container starts.

### Option B: Run Without Docker (Local Development)

**Backend (Windows PowerShell):**
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy ..\.env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

**Backend (Linux/macOS):**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

**Frontend (new terminal):**
```bash
cd frontend
npm install
npm run dev
```

- **Frontend**: `http://localhost:5173`
- **Backend API**: `http://127.0.0.1:8000`

### Option C: Production Deployment

Use `docker-compose.yml` combined with `docker-compose.prod.yml` behind an HTTPS reverse proxy (Nginx, Caddy, or Traefik), or deploy using [DEPLOYMENT.md](DEPLOYMENT.md).

---

## 9. Database Setup & Migrations

- **Production**: PostgreSQL 16 (`postgresql+psycopg2://...`).
- **Local Development / Testing**: SQLite (`sqlite:///./logisycript.db`).
- **Migrations**:
  ```bash
  cd backend
  alembic upgrade head
  ```
- Create a new migration after modifying `app/db/models.py`:
  ```bash
  alembic revision --autogenerate -m "describe_change"
  ```

---

## 10. API Documentation

- Base URL: `http://localhost:8000` (and versioned prefix `/api/v1`)
- Swagger UI: `/docs` (automatically disabled when `ENVIRONMENT=production` and `DEBUG=false`)
- ReDoc: `/redoc`
- Health & Readiness: `GET /health`, `GET /ready`

---

## 11. Testing & Quality Checks

**Backend Tests (`pytest`):**
```bash
cd backend
pytest tests/ -v --tb=short
```

**Frontend Lint, Tests & Build:**
```bash
cd frontend
npm run lint
npm test
npm run build
```

---

## 12. AI Provider Configuration

LogiSycript supports **Google Gemini** (`google-genai` SDK, default `gemini-2.5-flash`), **OpenAI** (`gpt-4o-mini`), **Anthropic Claude** (`claude-haiku-5-5`), and **NVIDIA NIM** (`meta/llama-3.3-70b-instruct` with configurable `NVIDIA_BASE_URL`).

- Permanent errors (invalid API keys, insufficient credits/quota, retired/missing models) are **not** retried on the failing provider; when `AI_ALLOW_FALLBACK=true`, orchestration automatically switches to the next configured provider.
- Transient rate limits (`429`) and upstream timeouts are retried with bounded backoff.
- Inspect provider status via `GET /ai/health` (or run an admin-only live probe via `POST /ai/diagnose`).

---

## 13. Troubleshooting

- **Port 8000 or 5173 already in use**: Stop conflicting processes or remap ports in `docker-compose.yml`.
- **AI service returns 503**: Ensure at least one valid provider key is set in `.env` and `AI_PROVIDER` matches it. Check `GET /ai/health`.
- **Database migration errors**: Ensure `DATABASE_URL_SYNC` points to a reachable database and run `alembic upgrade head`.
- **CORS errors**: Add your frontend origin to `CORS_ORIGINS` and `FRONTEND_URL` in `.env`.

---

## 14. Security

See [SECURITY.md](SECURITY.md) for secret management, JWT rotation, user-level data isolation, code execution isolation, and vulnerability reporting.

---

## 15. Roadmap

- **Completed**: Auth + JWT refresh rotation, Role-based access, Dashboard, Code Mentor (`Code It` & `Learn`), Bug Vault + deterministic Metric Score, Adaptive Micro-Challenges, Analytics, History, Profile & Settings, Multi-LLM Orchestration, Docker & Alembic setup, CI workflow.
- **In Progress / Configurable External Integrations**: Live Judge0 execution, Stripe live checkout, SendGrid email delivery, GitHub App PR commenting, VS Code extension packaging.

---

## 16. License

Licensing for this repository has not yet been specified. Add a `LICENSE` file before public distribution.
