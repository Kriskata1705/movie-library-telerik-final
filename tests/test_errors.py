from fastapi.testclient import TestClient
from app.main import app
from app.services import movie_service


def test_missing_token_has_our_error_format(anon_client):
    response = anon_client.get("/movies")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "unauthorized"
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_unusual_input_is_rejected(client):
    # Both used to reach SQLite and cause a 500
    assert client.post("/movies", json={"title": "\x00"}).status_code == 422
    assert client.get("/movies", params={"title": "a" * 60000}).status_code == 422


def test_unexpected_error_hides_details(client, monkeypatch):
    def broken(*args):
        raise RuntimeError("secret detail")

    monkeypatch.setattr(movie_service, "list_movies", broken)
    # By default TestClient raises server errors instead of returning the response
    safe_client = TestClient(
        app, headers=client.headers, raise_server_exceptions=False
    )

    response = safe_client.get("/movies")

    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    assert "secret detail" not in response.text