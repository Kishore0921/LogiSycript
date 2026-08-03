import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import settings

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["app"] == "LogiSycript API"


def test_auth_flow():
    email = "testuser_unique_123@example.com"
    # Register
    reg_resp = client.post("/register", json={
        "name": "Test User",
        "email": email,
        "password": "password123",
        "role": "student"
    })
    assert reg_resp.status_code in [200, 400]  # 400 if already exists

    # Login
    login_resp = client.post("/login", json={
        "email": email,
        "password": "password123"
    })
    assert login_resp.status_code == 200
    data = login_resp.json()
    assert "access_token" in data
    assert data["user"]["email"] == email


def test_multi_llm_config():
    # Verify settings has multi-LLM configuration attributes
    assert hasattr(settings, "NVIDIA_API_KEY")
    assert hasattr(settings, "OPENAI_API_KEY")
    assert hasattr(settings, "GEMINI_API_KEY")
    assert settings.NVIDIA_BASE_URL == "https://integrate.api.nvidia.com/v1"
