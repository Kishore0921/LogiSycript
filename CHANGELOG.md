# Changelog

## [1.0.0] — 2026-12-28

### Added
- Migrated Gemini integration from deprecated `google-generativeai` to `google-genai` SDK (`gemini-2.5-flash`).
- Updated NVIDIA NIM (`meta/llama-3.3-70b-instruct`) and Anthropic (`claude-haiku-5-5`) model defaults with intelligent permanent-vs-retryable error classification and admin `POST /ai/diagnose`.
- Added Redis Pub/Sub bridge + WebSocket membership authorization to Collaboration.
- Added Vitest + React Testing Library test suite (`frontend/src/__tests__/app.test.jsx`) and expanded backend AI/module test suite (`backend/tests/test_ai_and_modules.py`).
- Alembic database migrations (`backend/alembic/`) and PostgreSQL connection pooling.
- Refresh token rotation (`/refresh`, `/logout`), password strength validation, and account deletion (`DELETE /profile`).
- Multi-LLM orchestration with OpenAI, Google Gemini, Anthropic Claude, and NVIDIA NIM + `/ai/health` endpoint.
- Deterministic backend-enforced Bug Vault Metric Score clamping and normalized `Bug` persistence.
- Adaptive micro-challenge linking (`analysis_id`), duplicate prevention, `Challenges` & `ChallengeDetail` pages, and idempotent XP/streak rewards.
- Modular routes for Gamification, Notifications, Collaboration (WebSocket), Billing (Stripe webhooks), Institution Admin, GitHub webhooks, and Isolated Execution (Judge0).
- `Settings.jsx`, `NotificationBell.jsx`, `Leaderboard.jsx`, `Collaboration.jsx`, `Pricing.jsx`, and History detail/delete views.
- Production Dockerfiles, `docker-compose.yml`, `docker-compose.prod.yml`, `.dockerignore`, `.gitignore`, and `.github/workflows/ci.yml`.
- Comprehensive documentation (`README.md`, `PROJECT_AUDIT.md`, `ARCHITECTURE.md`, `DEPLOYMENT.md`, `SECURITY.md`, `CONTRIBUTING.md`).

### Fixed
- Resolved all 29 ESLint errors and 1 warning in `frontend/`.
- Fixed `Profile.jsx` password change form and `AuthContext.jsx` / `History.jsx` hook issues.
- Removed `.env` and `*.pyc` files from Git tracking.
