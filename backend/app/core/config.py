from typing import List, Optional
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",
    )

    # ── App ───────────────────────────────────────────────────────
    APP_NAME: str = "LogiSycript API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"  # development | staging | production | test
    DEBUG: bool = False
    FRONTEND_URL: str = "http://localhost:5173"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"
    API_V1_PREFIX: str = "/api/v1"

    # ── Database ──────────────────────────────────────────────────
    DATABASE_URL: str = "sqlite:///./logisycript.db"
    DATABASE_URL_SYNC: str = "sqlite:///./logisycript.db"
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20

    # ── Redis / Celery ────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # ── Security ──────────────────────────────────────────────────
    SECRET_KEY: str = "change-me-in-production-use-32-char-random-string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ── Rate Limiting ─────────────────────────────────────────────
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_DEFAULT: str = "100/minute"
    RATE_LIMIT_AI: str = "30/minute"

    # ── AI Providers (Multi-LLM Orchestration) ───────────────────
    NVIDIA_API_KEY: Optional[str] = None
    NVIDIA_BASE_URL: str = "https://integrate.api.nvidia.com/v1"
    NVIDIA_MODEL: str = "meta/llama-3.1-70b-instruct"
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    ANTHROPIC_API_KEY: Optional[str] = None
    ANTHROPIC_MODEL: str = "claude-3-5-haiku-latest"
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-2.0-flash"
    AI_PROVIDER: str = "nvidia"  # "nvidia", "openai", "anthropic", or "gemini"
    AI_ALLOW_FALLBACK: bool = True
    AI_TIMEOUT_SECONDS: int = 45

    # ── Code Execution ────────────────────────────────────────────
    CODE_EXECUTOR: str = "disabled"  # "disabled" | "judge0" | "sandbox"
    JUDGE0_API_URL: str = "https://judge0-ce.p.rapidapi.com"
    JUDGE0_API_KEY: Optional[str] = None
    EXECUTION_TIMEOUT_SECONDS: int = 5
    EXECUTION_MEMORY_MB: int = 128

    # ── RAG / Vector Store ────────────────────────────────────────
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8100
    RAG_ENABLED: bool = True

    # ── OAuth ─────────────────────────────────────────────────────
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GITHUB_CLIENT_ID: Optional[str] = None
    GITHUB_CLIENT_SECRET: Optional[str] = None
    ALLOW_MOCK_OAUTH: bool = True

    # ── Notifications ─────────────────────────────────────────────
    SENDGRID_API_KEY: Optional[str] = None
    SENDGRID_FROM_EMAIL: str = "noreply@logisycript.com"
    PUSH_PROVIDER: str = "fcm"  # "fcm" or "onesignal"
    FCM_SERVER_KEY: Optional[str] = None
    ONESIGNAL_APP_ID: Optional[str] = None
    ONESIGNAL_API_KEY: Optional[str] = None

    # ── Stripe Billing ────────────────────────────────────────────
    STRIPE_SECRET_KEY: Optional[str] = None
    STRIPE_PUBLISHABLE_KEY: Optional[str] = None
    STRIPE_WEBHOOK_SECRET: Optional[str] = None
    STRIPE_PRICE_PRO: Optional[str] = None
    STRIPE_PRICE_INSTITUTION: Optional[str] = None

    # ── GitHub Bot ────────────────────────────────────────────────
    GITHUB_APP_ID: Optional[str] = None
    GITHUB_APP_PRIVATE_KEY: Optional[str] = None
    GITHUB_WEBHOOK_SECRET: Optional[str] = None

    # ── Logging ───────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"

    @field_validator("DEBUG")
    @classmethod
    def prevent_debug_in_prod(cls, v: bool, info) -> bool:
        env = (info.data.get("ENVIRONMENT") or "development").lower()
        if env == "production" and v:
            return False
        return v

    def get_cors_origins(self) -> List[str]:
        origins = [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]
        if self.FRONTEND_URL and self.FRONTEND_URL not in origins:
            origins.append(self.FRONTEND_URL)
        return origins

    def validate_production_settings(self) -> None:
        if self.ENVIRONMENT.lower() == "production":
            if "change-me" in self.SECRET_KEY or len(self.SECRET_KEY) < 32:
                raise RuntimeError(
                    "SECRET_KEY must be set to a strong random string (>=32 chars) in production."
                )


settings = Settings()
