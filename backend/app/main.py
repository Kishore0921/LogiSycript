import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from sqlalchemy import text
from app.api.routes import (
    ai_health,
    analytics,
    auth,
    billing,
    bugvault,
    challenges,
    collaboration,
    dashboard,
    execution,
    gamification,
    github_bot,
    history,
    institution,
    mentor,
    notifications,
    profile,
)
from app.core.config import settings
from app.db.database import SessionLocal, init_db
from app.middleware.security import SecurityHeadersMiddleware, limiter

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))
logger = logging.getLogger("logisycript")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings.validate_production_settings()
    if settings.ENVIRONMENT.lower() != "production":
        init_db()
    yield


is_prod = settings.ENVIRONMENT.lower() == "production" and not settings.DEBUG
app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered Coding Mentor and Code Analysis Platform",
    version=settings.APP_VERSION,
    docs_url=None if is_prod else "/docs",
    redoc_url=None if is_prod else "/redoc",
    openapi_url=None if is_prod else "/openapi.json",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(_request: Request, exc: Exception):
    logger.exception("Unhandled server error: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred."},
    )


_ROUTERS = [
    auth.router,
    mentor.router,
    bugvault.router,
    dashboard.router,
    analytics.router,
    history.router,
    challenges.router,
    profile.router,
    gamification.router,
    notifications.router,
    collaboration.router,
    billing.router,
    institution.router,
    github_bot.router,
    execution.router,
    ai_health.router,
]

for r in _ROUTERS:
    app.include_router(r)
    app.include_router(r, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["Health"])
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": None if is_prod else "/docs",
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}


@app.get("/ready", tags=["Health"])
async def readiness():
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        return {"status": "ready", "database": "connected"}
    except Exception:
        return JSONResponse(status_code=503, content={"status": "not_ready", "database": "disconnected"})
