import os
import sys
from unittest.mock import AsyncMock, patch

# Use isolated test DB before importing app
os.environ["DATABASE_URL"] = "sqlite:///./test_suite.db"
os.environ["DATABASE_URL_SYNC"] = "sqlite:///./test_suite.db"
os.environ["ENVIRONMENT"] = "test"
os.environ["RATE_LIMIT_ENABLED"] = "false"

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings
from app.db.database import Base, engine


@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    if os.path.exists("test_suite.db"):
        os.remove("test_suite.db")


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def _register_and_login(client: TestClient, email: str, role: str = "student"):
    reg = client.post(
        "/register",
        json={
            "name": "Test Learner",
            "email": email,
            "password": "Password123",
            "role": role,
        },
    )
    assert reg.status_code == 201, reg.text
    return reg.json()


def test_health_and_readiness(client: TestClient):
    assert client.get("/health").status_code == 200
    assert client.get("/health").json() == {"status": "healthy"}
    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.json()["database"] == "connected"
    assert client.get("/").json()["app"] == "LogiSycript API"


def test_auth_refresh_logout_and_password_change(client: TestClient):
    data = _register_and_login(client, "alice@example.com", role="student")
    access = data["access_token"]
    refresh = data["refresh_token"]
    assert access and refresh
    headers = {"Authorization": f"Bearer {access}"}

    # Refresh token rotation
    ref_resp = client.post("/refresh", json={"refresh_token": refresh})
    assert ref_resp.status_code == 200
    new_refresh = ref_resp.json()["refresh_token"]
    assert new_refresh != refresh

    # Old refresh token is revoked
    reuse = client.post("/refresh", json={"refresh_token": refresh})
    assert reuse.status_code == 401

    # Profile update & password change
    prof = client.put("/profile", json={"name": "Alice Updated", "role": "professional"}, headers=headers)
    assert prof.status_code == 200
    assert prof.json()["name"] == "Alice Updated"
    assert prof.json()["role"] == "professional"

    pwd = client.put(
        "/profile/password",
        json={"current_password": "Password123", "new_password": "NewPassword456"},
        headers=headers,
    )
    assert pwd.status_code == 200

    # Login with new password
    login_resp = client.post("/login", json={"email": "alice@example.com", "password": "NewPassword456"})
    assert login_resp.status_code == 200

    # Logout revokes refresh token
    out = client.post("/logout", json={"refresh_token": new_refresh})
    assert out.status_code == 200


def test_mentor_codeit_and_learn_mocked_ai(client: TestClient):
    data = _register_and_login(client, "mentor@example.com")
    headers = {"Authorization": f"Bearer {data['access_token']}"}

    mock_codeit = {
        "problem_understanding": "Find an element in sorted array.",
        "logical_approach": "Divide search space in half.",
        "step_by_step_explanation": ["Step 1", "Step 2"],
        "algorithm": "Binary Search",
        "explanation": "Binary search halves the range each step.",
        "example_code": "def bs(a, x): return 0",
        "language": "Python",
        "best_practice_solution": "import bisect",
        "complexity": {"time": "O(log n)", "space": "O(1)", "explanation": "Halving"},
        "key_concepts": ["Binary Search"],
        "common_pitfalls": ["Off-by-one"],
        "_provider_used": "mock",
        "_latency_ms": 12.0,
    }
    mock_learn = {
        "concept_introduction": "Recursion intro",
        "definition": "Function calling itself",
        "beginner_explanation": "A function calls itself with smaller input.",
        "real_world_example": "Russian nesting dolls",
        "key_concepts": [{"name": "Base Case", "description": "Stops recursion"}],
        "related_topics": ["Call Stack"],
        "learning_tips": ["Always define base case"],
        "practice_exercise": "Write factorial(n)",
        "_provider_used": "mock",
        "_latency_ms": 10.0,
    }

    with patch("app.services.ai_service.get_codeit_response", new=AsyncMock(return_value=mock_codeit)):
        r1 = client.post("/mentor/codeit", json={"question": "How does binary search work?", "language": "Python"}, headers=headers)
        assert r1.status_code == 200
        assert r1.json()["response_type"] == "Code It"

    with patch("app.services.ai_service.get_learn_response", new=AsyncMock(return_value=mock_learn)):
        r2 = client.post("/mentor/learn", json={"question": "Explain recursion", "language": "Python"}, headers=headers)
        assert r2.status_code == 200
        assert r2.json()["response_type"] == "Learn"


def test_bugvault_score_clamping_challenge_and_isolation(client: TestClient):
    u1 = _register_and_login(client, "bob@example.com")
    u2 = _register_and_login(client, "carol@example.com")
    h1 = {"Authorization": f"Bearer {u1['access_token']}"}
    h2 = {"Authorization": f"Bearer {u2['access_token']}"}

    # AI returns out-of-range total_score=999; backend must clamp and recalculate (12+15+10+10 = 47.0)
    mock_analysis = {
        "metrics": {
            "correctness": 12,
            "readability": 15,
            "maintainability": 10,
            "efficiency": 10,
            "total_score": 999,
            "justification": "Needs edge case handling",
        },
        "error_analysis": {
            "syntax_errors": [],
            "logic_errors": ["Missing base case"],
            "runtime_risks": ["RecursionError"],
        },
        "debugged_code": "def f(n): return 1 if n <= 1 else n * f(n-1)",
        "optimization_suggestions": [{"title": "Use iterative loop", "description": "Avoid stack overflow", "impact": "High"}],
        "complexity": {"time": "O(n)", "space": "O(n)", "explanation": "Linear recursion"},
        "weak_concept": "Recursion Base Cases",
        "overall_feedback": "Good start, add base case.",
        "_provider_used": "mock",
        "_latency_ms": 20.0,
    }
    mock_challenge = {
        "title": "Safe Factorial",
        "description": "Implement factorial with proper base case.",
        "difficulty": "Easy",
        "starter_code": "def fact(n):\n    pass",
        "learning_objective": "Master base cases",
        "expected_io": "fact(5) -> 120",
        "constraints": "0 <= n <= 20",
        "test_cases": ["fact(0) == 1", "fact(5) == 120"],
        "_provider_used": "mock",
        "_latency_ms": 15.0,
    }

    with (
        patch("app.services.ai_service.analyze_code", new=AsyncMock(return_value=mock_analysis)),
        patch("app.services.ai_service.generate_micro_challenge", new=AsyncMock(return_value=mock_challenge)),
    ):
        resp = client.post(
            "/bugvault/analyze",
            json={"code": "def f(n): return n * f(n-1)", "language": "Python", "problem_statement": "Factorial"},
            headers=h1,
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["metrics"]["total_score"] == 47.0
        assert body["micro_challenge_generated"] is True
        challenge_id = body["micro_challenge"]["id"]
        analysis_id = body["analysis_id"]

    # User 2 must NOT see User 1's challenge or analysis
    assert client.get(f"/challenges/{challenge_id}", headers=h2).status_code == 404
    assert client.get(f"/history/analyses/{analysis_id}", headers=h2).status_code == 404

    # User 1 submits & completes challenge (idempotent XP/streak on repeat)
    sub = client.post("/challenges/submit", json={"challenge_id": challenge_id, "code": "def fact(n): return 1"}, headers=h1)
    assert sub.status_code == 200
    comp1 = client.post("/challenges/complete", json={"challenge_id": challenge_id}, headers=h1)
    assert comp1.status_code == 200
    assert comp1.json()["already_completed"] is False
    xp_after_first = comp1.json()["total_xp"]

    comp2 = client.post("/challenges/complete", json={"challenge_id": challenge_id}, headers=h1)
    assert comp2.status_code == 200
    assert comp2.json()["already_completed"] is True
    assert comp2.json()["total_xp"] == xp_after_first

    # Dashboard, Analytics, History, Gamification, Notifications
    dash = client.get("/dashboard", headers=h1)
    assert dash.status_code == 200
    assert dash.json()["stats"]["total_analyses"] == 1
    assert dash.json()["stats"]["challenges_completed"] == 1

    with patch("app.services.ai_service.get_ai_recommendations", new=AsyncMock(return_value={"recommendations": ["Practice recursion"]})):
        ana = client.get("/analytics?days=30", headers=h1)
        assert ana.status_code == 200
        assert ana.json()["challenge_stats"]["completed"] == 1

    hist = client.get("/history/analyses", headers=h1)
    assert hist.status_code == 200
    assert hist.json()["total"] == 1

    gami = client.get("/gamification/profile", headers=h1)
    assert gami.status_code == 200
    assert gami.json()["total_xp"] > 0

    notifs = client.get("/notifications", headers=h1)
    assert notifs.status_code == 200
    assert notifs.json()["unread_count"] >= 1


def test_security_and_rbac(client: TestClient):
    u = _register_and_login(client, "student_rbac@example.com", role="student")
    headers = {"Authorization": f"Bearer {u['access_token']}"}
    # Student cannot access institution admin console
    assert client.get("/institution/dashboard", headers=headers).status_code == 403
    # Unauthenticated access rejected
    assert client.get("/dashboard").status_code == 401
    # Multi-LLM config attributes exist
    assert hasattr(settings, "NVIDIA_API_KEY")
    assert hasattr(settings, "ANTHROPIC_API_KEY")
