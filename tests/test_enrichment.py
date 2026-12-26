import httpx
import pytest
from app.clients import omdb_client
from app.clients.omdb_client import OmdbError
from app.services import enrichment_service

# Saved at import time, before conftest replaces it with an empty function
real_enrich_movie = enrichment_service.enrich_movie

FOUND = {"Response": "True", "imdbRating": "8.3"}
NO_RATING = {"Response": "True", "imdbRating": "N/A"}
NOT_FOUND = {"Response": "False", "Error": "Movie not found!"}


@pytest.fixture
def enrichment(monkeypatch):
    monkeypatch.setattr(enrichment_service, "enrich_movie", real_enrich_movie)


def fake_omdb(monkeypatch, status_code=200, **response):
    # Replaces the HTTP call and remembers the parameters it was called with
    sent = {}

    def fake_get(url, params, timeout):
        sent.update(params)
        return httpx.Response(status_code, **response)

    monkeypatch.setattr(httpx, "get", fake_get)
    return sent


def create_heat(client):
    return client.post("/movies", json={"title": "Heat", "release_year": 1995}).json()


def test_rating_is_added_after_the_response(client, enrichment, monkeypatch):
    sent = fake_omdb(monkeypatch, json=FOUND)

    created = create_heat(client)

    # The response was built before the lookup
    assert created["rating"] is None
    assert created["enrichment_status"] == "pending"
    # TestClient waits for background tasks, so the result is already saved
    movie = client.get(f"/movies/{created['id']}").json()
    assert movie["rating"] == 8.3
    assert movie["enrichment_status"] == "done"
    assert sent["t"] == "Heat"
    assert sent["y"] == 1995


@pytest.mark.parametrize("body", [NOT_FOUND, NO_RATING])
def test_movie_without_rating_is_not_found(client, enrichment, monkeypatch, body):
    fake_omdb(monkeypatch, json=body)

    movie_id = create_heat(client)["id"]

    movie = client.get(f"/movies/{movie_id}").json()
    assert movie["rating"] is None
    assert movie["enrichment_status"] == "not_found"


def test_timeout_does_not_break_creation(client, enrichment, monkeypatch):
    def slow_get(*args, **kwargs):
        raise httpx.ReadTimeout("too slow")

    monkeypatch.setattr(httpx, "get", slow_get)

    response = client.post("/movies", json={"title": "Heat"})

    assert response.status_code == 201
    movie = client.get(f"/movies/{response.json()['id']}").json()
    assert movie["enrichment_status"] == "failed"


@pytest.mark.parametrize(
    "answer",
    [
        {"status_code": 401, "json": {"Response": "False", "Error": "Invalid API key!"}},
        {"json": {"Response": "False", "Error": "Request limit reached!"}},
        {"json": {"unexpected": "format"}},
        {"text": "<html>not json</html>"},
    ],
)
def test_bad_omdb_answers_raise_omdb_error(monkeypatch, answer):
    fake_omdb(monkeypatch, **answer)

    with pytest.raises(OmdbError):
        omdb_client.fetch_rating("Heat")


def test_manual_rating_is_not_overwritten(client, monkeypatch):
    movie_id = create_heat(client)["id"]
    body = {"title": "Heat", "director": None, "release_year": 1995, "rating": 10}
    client.put(f"/movies/{movie_id}", json=body)
    fake_omdb(monkeypatch, json=FOUND)

    # The background task finishes after the admin has set a rating
    real_enrich_movie(movie_id, "Heat", 1995)

    assert client.get(f"/movies/{movie_id}").json()["rating"] == 10


def test_deleted_movie_is_ignored(client, monkeypatch):
    movie_id = create_heat(client)["id"]
    client.delete(f"/movies/{movie_id}")
    fake_omdb(monkeypatch, json=FOUND)

    real_enrich_movie(movie_id, "Heat", 1995)

    assert client.get(f"/movies/{movie_id}").status_code == 404