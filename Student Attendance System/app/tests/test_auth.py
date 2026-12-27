from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_login_page_loads():
    res = client.get("/login")
    assert res.status_code == 200
    assert "Sign In" in res.text


def test_unauthenticated_api_me_rejected():
    res = client.get("/api/me")
    assert res.status_code == 401