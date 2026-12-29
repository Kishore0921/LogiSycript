import hashlib
import hmac
import json
import os
from unittest.mock import AsyncMock, MagicMock, patch

os.environ["DATABASE_URL"] = "sqlite:///./test_suite.db"
os.environ["DATABASE_URL_SYNC"] = "sqlite:///./test_suite.db"
os.environ["ENVIRONMENT"] = "test"
os.environ["RATE_LIMIT_ENABLED"] = "false"

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings
from app.db.database import Base, SessionLocal, engine
from app.db.models import RoleEnum, User
from app.services import ai_service, execution_service


class _FakeHTTPError(Exception):
    def __init__(self, message: str, status_code: int, headers: dict | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.response = MagicMock(status_code=status_code, headers=headers or {})


@pytest.fixture(scope="module")
def client():
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def reset_ai_metrics():
    ai_service._provider_metrics.clear()
    yield
    ai_service._provider_metrics.clear()


def _create_user_and_token(client: TestClient, email: str, role: str = "student"):
    resp = client.post(
        "/register",
        json={"name": "Tester", "email": email, "password": "Password123", "role": role},
    )
    if resp.status_code == 201:
        return resp.json()
    login = client.post("/login", json={"email": email, "password": "Password123"})
    return login.json()


def test_ai_error_classification_permanent_vs_retryable():
    auth_err = ai_service.classify_provider_exception(_FakeHTTPError("Invalid API key", 401))
    assert auth_err.category == ai_service.STATUS_AUTH_FAILURE
    assert auth_err.retryable is False

    quota_err = ai_service.classify_provider_exception(
        _FakeHTTPError("You exceeded your current quota, insufficient_quota", 429)
    )
    assert quota_err.category == ai_service.STATUS_INSUFFICIENT_CREDITS
    assert quota_err.retryable is False

    eol_err = ai_service.classify_provider_exception(_FakeHTTPError("Model end of life", 410))
    assert eol_err.category == ai_service.STATUS_RETIRED_MODEL
    assert eol_err.retryable is False

    not_found_err = ai_service.classify_provider_exception(_FakeHTTPError("model_not_found", 404))
    assert not_found_err.category == ai_service.STATUS_MODEL_NOT_FOUND
    assert not_found_err.retryable is False

    rate_err = ai_service.classify_provider_exception(
        _FakeHTTPError("Too many requests", 429, headers={"retry-after": "0.2"})
    )
    assert rate_err.category == ai_service.STATUS_RATE_LIMITED
    assert rate_err.retryable is True
    assert rate_err.retry_after == 0.2


@pytest.mark.asyncio
async def test_ai_permanent_error_not_retried_and_fallback_works(monkeypatch):
    monkeypatch.setattr(settings, "AI_PROVIDER", "nvidia")
    monkeypatch.setattr(settings, "AI_ALLOW_FALLBACK", True)

    nvidia_mock = AsyncMock(side_effect=ai_service.AIProviderError(ai_service.STATUS_RETIRED_MODEL, retryable=False))
    gemini_mock = AsyncMock(return_value='{"recommendations": ["Practice loops"]}')

    with patch.object(
        ai_service,
        "_get_configured_providers",
        return_value=[("nvidia", nvidia_mock), ("gemini", gemini_mock)],
    ):
        res = await ai_service._ai_call("sys", "prompt", schema=ai_service.RecommendationsResponseSchema)
        assert nvidia_mock.call_count == 1  # Never retried permanent 410
        assert gemini_mock.call_count == 1
        assert res["recommendations"] == ["Practice loops"]
        assert res["_provider_used"] == "gemini"


@pytest.mark.asyncio
async def test_ai_respects_no_fallback_setting(monkeypatch):
    monkeypatch.setattr(settings, "AI_ALLOW_FALLBACK", False)
    openai_mock = AsyncMock(side_effect=ai_service.AIProviderError(ai_service.STATUS_INSUFFICIENT_CREDITS, retryable=False))
    gemini_mock = AsyncMock(return_value='{"recommendations": ["Should not be called"]}')

    with (
        patch.object(settings, "OPENAI_API_KEY", "sk-test-valid-key"),
        patch.object(settings, "GEMINI_API_KEY", "gm-test-valid-key"),
        patch.object(ai_service, "_call_openai", openai_mock),
        patch.object(ai_service, "_call_gemini", gemini_mock),
        patch.object(settings, "AI_PROVIDER", "openai"),
    ):
        res = await ai_service._ai_call("sys", "prompt", schema=ai_service.RecommendationsResponseSchema)
        assert res["error"] is True
        assert res["error_category"] == ai_service.STATUS_INSUFFICIENT_CREDITS
        assert gemini_mock.call_count == 0


@pytest.mark.asyncio
async def test_ai_transient_rate_limit_retries_once_then_succeeds():
    rate_err = ai_service.AIProviderError(ai_service.STATUS_RATE_LIMITED, retryable=True, retry_after=0.05)
    gemini_mock = AsyncMock(side_effect=[rate_err, '{"recommendations": ["Recovered"]}'])

    with patch.object(ai_service, "_get_configured_providers", return_value=[("gemini", gemini_mock)]):
        res = await ai_service._ai_call("sys", "prompt", schema=ai_service.RecommendationsResponseSchema)
        assert gemini_mock.call_count == 2
        assert res["recommendations"] == ["Recovered"]


def test_ai_health_and_admin_diagnose(client: TestClient):
    student = _create_user_and_token(client, "ai_student@example.com", role="student")
    s_headers = {"Authorization": f"Bearer {student['access_token']}"}

    health = client.get("/ai/health", headers=s_headers)
    assert health.status_code == 200
    body = health.json()
    assert "providers" in body
    assert "fallback_available" in body
    # Student cannot invoke admin diagnose
    assert client.post("/ai/diagnose", json={}, headers=s_headers).status_code == 403

    # Promote a user to institution_admin in DB to test /ai/diagnose
    admin = _create_user_and_token(client, "ai_admin@example.com", role="professional")
    db = SessionLocal()
    try:
        u = db.query(User).filter(User.email == "ai_admin@example.com").first()
        u.role = RoleEnum.institution_admin
        db.commit()
    finally:
        db.close()

    a_headers = {"Authorization": f"Bearer {admin['access_token']}"}
    diag = client.post("/ai/diagnose", json={"provider": "gemini"}, headers=a_headers)
    assert diag.status_code == 200
    assert "status" in diag.json()


@pytest.mark.asyncio
async def test_execution_service_states(monkeypatch):
    monkeypatch.setattr(settings, "CODE_EXECUTOR", "disabled")
    res_disabled = await execution_service.execute_code("print(1)", "Python")
    assert res_disabled["executed"] is False

    monkeypatch.setattr(settings, "CODE_EXECUTOR", "judge0")
    monkeypatch.setattr(settings, "JUDGE0_API_KEY", "real-test-key")

    res_unsup = await execution_service.execute_code("echo 1", "Brainfuck")
    assert res_unsup["executed"] is False

    # Mock timeout (status.id == 5)
    mock_resp = MagicMock(status_code=200)
    mock_resp.json.return_value = {"status": {"id": 5, "description": "Time Limit Exceeded"}, "stdout": "", "stderr": "", "time": "5.0", "memory": 1024}
    mock_client = AsyncMock()
    mock_client.__aenter__.return_value.post = AsyncMock(return_value=mock_resp)
    with patch("httpx.AsyncClient", return_value=mock_client):
        res_to = await execution_service.execute_code("while True: pass", "Python")
        assert res_to["executed"] is True
        assert res_to["timed_out"] is True
        assert res_to["exit_code"] == 1


def test_collab_notifications_github_and_billing(client: TestClient):
    u1 = _create_user_and_token(client, "collab1@example.com")
    u2 = _create_user_and_token(client, "collab2@example.com")
    h1 = {"Authorization": f"Bearer {u1['access_token']}"}
    h2 = {"Authorization": f"Bearer {u2['access_token']}"}

    # Create session as u1
    sess = client.post("/collab/sessions", json={"title": "Pair Debug", "language": "python"}, headers=h1)
    assert sess.status_code == 200
    code = sess.json()["session_code"]

    # u2 cannot PUT before joining
    assert client.put(f"/collab/sessions/{code}", json={"code_content": "x=1"}, headers=h2).status_code == 403
    # u2 joins via GET, then can PUT
    assert client.get(f"/collab/sessions/{code}", headers=h2).status_code == 200
    assert client.put(f"/collab/sessions/{code}", json={"code_content": "x=1"}, headers=h2).status_code == 200

    # Billing plans
    plans = client.get("/billing/plans")
    assert plans.status_code == 200
    assert "plans" in plans.json()

    # GitHub webhook HMAC verification
    with patch.object(settings, "GITHUB_WEBHOOK_SECRET", "gh-secret-123"):
        payload = json.dumps({"action": "opened", "pull_request": {"number": 42}, "repository": {"full_name": "org/repo"}}).encode()
        sig = "sha256=" + hmac.new(b"gh-secret-123", payload, hashlib.sha256).hexdigest()
        bad = client.post("/github/webhook", content=payload, headers={"X-Hub-Signature-256": "sha256=bad", "X-GitHub-Event": "pull_request"})
        assert bad.status_code == 401
        ok = client.post("/github/webhook", content=payload, headers={"X-Hub-Signature-256": sig, "X-GitHub-Event": "pull_request"})
        assert ok.status_code == 200
        assert ok.json()["pr_number"] == 42
