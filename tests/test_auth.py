from datetime import datetime, timedelta, timezone
import jwt
from app import config

NEW_USER = {"username": "kris", "password": "strong-password"}
MOVIE = {"title": "Heat", "director": None, "release_year": 1995, "rating": None}


def test_register_and_login(anon_client):
    response = anon_client.post("/auth/register", json=NEW_USER)

    assert response.status_code == 201
    assert response.json() == {"id": 1, "username": "kris", "role": "USER"}
    token = anon_client.post("/auth/login", data=NEW_USER).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert anon_client.get("/movies", headers=headers).status_code == 200


def test_cannot_register_as_admin(anon_client):
    response = anon_client.post("/auth/register", json=NEW_USER | {"role": "ADMIN"})

    assert response.status_code == 422


def test_duplicate_username(anon_client):
    anon_client.post("/auth/register", json=NEW_USER)

    response = anon_client.post("/auth/register", json=NEW_USER)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "username_taken"


def test_wrong_credentials(anon_client):
    anon_client.post("/auth/register", json=NEW_USER)

    for username, password in (("kris", "wrong-password"), ("nobody", "whatever1")):
        response = anon_client.post(
            "/auth/login", data={"username": username, "password": password}
        )
        assert response.status_code == 401


def test_movies_require_token(anon_client):
    assert anon_client.get("/movies").status_code == 401
    assert anon_client.post("/movies", json=MOVIE).status_code == 401


def test_expired_and_forged_tokens_are_rejected(anon_client, user_headers):
    now = datetime.now(timezone.utc)
    expired = jwt.encode(
        {"sub": "1", "exp": now - timedelta(minutes=1)},
        config.SECRET_KEY,
        algorithm="HS256",
    )
    forged = jwt.encode(
        {"sub": "1", "exp": now + timedelta(minutes=5)},
        "another-secret-key-at-least-32-bytes-long",
        algorithm="HS256",
    )

    for token in (expired, forged, "garbage"):
        headers = {"Authorization": f"Bearer {token}"}
        assert anon_client.get("/movies", headers=headers).status_code == 401


def test_user_is_read_only(anon_client, user_headers):
    assert anon_client.get("/movies", headers=user_headers).status_code == 200

    for method, url, body in (
        ("POST", "/movies", {"title": "Heat"}),
        ("PUT", "/movies/1", MOVIE),
        ("DELETE", "/movies/1", None),
    ):
        response = anon_client.request(method, url, json=body, headers=user_headers)
        assert response.status_code == 403


def test_too_long_password(anon_client):
    long_password = "a" * 73

    register = anon_client.post(
        "/auth/register", json={"username": "kris", "password": long_password}
    )
    login = anon_client.post(
        "/auth/login", data={"username": "kris", "password": long_password}
    )

    assert register.status_code == 422
    assert login.status_code == 401