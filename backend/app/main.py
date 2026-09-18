from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.database import init_db
from app.api.routes import auth, mentor, bugvault, dashboard, analytics, history, challenges, profile

app = FastAPI(
    title="LogiSycript API",
    description="AI-powered Coding Mentor and Code Analysis Platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── CORS ─────────────────────────────────────────────────────────────────
origins = [
    settings.FRONTEND_URL,
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "https://logisycript.onrender.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Startup ───────────────────────────────────────────────────────────────
@app.on_event("startup")
async def on_startup():
    init_db()


# ── Routers ───────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(mentor.router)
app.include_router(bugvault.router)
app.include_router(dashboard.router)
app.include_router(analytics.router)
app.include_router(history.router)
app.include_router(challenges.router)
app.include_router(profile.router)


@app.get("/", tags=["Health"])
async def root():
    return {
        "app": "LogiSycript API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy"}
