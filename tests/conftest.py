import pytest
from fastapi.testclient import TestClient
from app import config
from app.main import app
from app.services import auth_service, enrichment_service

PASSWORD = "test-password"


@pytest.fixture(autouse=True)
def no_enrichment(monkeypatch):
    # Tests must never call the real OMDb API
    monkeypatch.setattr(enrichment_service, "enrich_movie", lambda *args: None)


@pytest.fixture
def anon_client(tmp_path, monkeypatch):
    # Every test gets its own empty database and a test secret key
    monkeypatch.setattr(config, "DATABASE_PATH", str(tmp_path / "test.db"))
    monkeypatch.setattr(config, "SECRET_KEY", "test-secret-key-at-least-32-bytes-long")
    with TestClient(app) as test_client:
        yield test_client


def auth_headers(client, username, role):
    auth_service.register(username, PASSWORD, role)
    response = client.post(
        "/auth/login", data={"username": username, "password": PASSWORD}
    )
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def client(anon_client):
    # Logged in as admin by default
    anon_client.headers.update(auth_headers(anon_client, "admin", "ADMIN"))
    return anon_client


@pytest.fixture
def user_headers(anon_client):
    return auth_headers(anon_client, "reader", "USER")