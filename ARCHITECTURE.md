# LogiSycript Architecture

## High-Level Overview

LogiSycript follows a modular client-server architecture:

1. **Frontend (`frontend/`)**: React 19 SPA built with Vite 8 and Tailwind CSS v4. Uses Axios (`src/services/api.js`) with automatic JWT bearer attachment and refresh-token retry on `401`.
2. **Backend (`backend/app/`)**:
   - `api/routes/`: Thin HTTP/WebSocket route handlers.
   - `services/`: Business logic (`ai_service.py`, `rag_service.py`, `execution_service.py`, `gamification_service.py`, `notification_service.py`, `audit_service.py`).
   - `db/`: SQLAlchemy 2.0 ORM models and session management, backed by Alembic migrations.
   - `middleware/`: `SecurityHeadersMiddleware` and `slowapi` rate limiting.
3. **Data Layer**:
   - PostgreSQL 16 in Docker/production (`psycopg2-binary` with connection pooling).
   - SQLite for lightweight local development and isolated pytest runs.
   - Redis 7 for rate limiting / background broker support.

## Key Design Decisions

- **Deterministic Metric Scoring**: AI provides per-dimension scores (`correctness`, `readability`, `maintainability`, `efficiency`), which the backend clamps to `[0, 25]` and sums into `total_score` (`0–100`).
- **Prompt Injection Defense**: User-submitted code and prompts are wrapped in `<user_code>` and `<user_input>` XML delimiters with explicit system instructions to treat them strictly as data.
- **Execution Isolation**: Arbitrary user code is never executed inside the FastAPI process. Execution is delegated to an external Judge0 CE service when `CODE_EXECUTOR=judge0` is configured.
- **User Isolation**: All queries for questions, submissions, analyses, challenges, notifications, and RAG retrieval filter strictly by `current_user.id`.
