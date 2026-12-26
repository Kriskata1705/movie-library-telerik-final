from fastapi.testclient import TestClient

from app import config
from app.main import app


def test_health(tmp_path, monkeypatch):
    # Use a temporary database so tests never touch real data
    monkeypatch.setattr(config, "DATABASE_PATH", str(tmp_path / "test.db"))

    # "with" triggers the lifespan, so the tables are created
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}