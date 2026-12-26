def add_movie(client, title, **fields):
    return client.post("/movies", json={"title": title, **fields}).json()


def full_update(**changes):
    body = {"title": "Heat", "director": None, "release_year": 1995, "rating": None}
    return body | changes


def test_create_and_get_movie(client):
    response = client.post("/movies", json={"title": "  Heat  ", "release_year": 1995})

    assert response.status_code == 201
    movie = response.json()
    assert movie["title"] == "Heat"
    assert movie["rating"] is None
    assert movie["enrichment_status"] == "pending"
    assert client.get(f"/movies/{movie['id']}").json() == movie


def test_invalid_input_is_rejected(client):
    for body in (
        {"title": "   "},
        {"title": "Heat", "release_year": 1700},
        {"title": "Heat", "rating": 10},
    ):
        response = client.post("/movies", json=body)

        assert response.status_code == 422
        assert response.json()["error"]["code"] == "validation_error"


def test_filter_by_title(client):
    add_movie(client, "Heat")
    add_movie(client, "Alien")

    assert [m["title"] for m in client.get("/movies?title=hea").json()] == ["Heat"]
    # "%" is a normal character here, not a wildcard
    assert client.get("/movies", params={"title": "%"}).json() == []


def test_sort_by_rating_keeps_unrated_last(client):
    ids = [add_movie(client, name)["id"] for name in ("A", "B", "C")]
    client.put(f"/movies/{ids[0]}", json=full_update(title="A", rating=5))
    client.put(f"/movies/{ids[2]}", json=full_update(title="C", rating=9))

    descending = client.get("/movies?sort=rating_desc").json()
    ascending = client.get("/movies?sort=rating_asc").json()

    assert [m["title"] for m in descending] == ["C", "A", "B"]
    assert [m["title"] for m in ascending] == ["A", "C", "B"]


def test_update_movie(client):
    movie_id = add_movie(client, "Heat")["id"]

    response = client.put(f"/movies/{movie_id}", json=full_update(rating=8.3))

    assert response.status_code == 200
    assert response.json()["rating"] == 8.3
    assert response.json()["enrichment_status"] == "done"


def test_delete_movie(client):
    movie_id = add_movie(client, "Heat")["id"]

    assert client.delete(f"/movies/{movie_id}").status_code == 204
    assert client.get(f"/movies/{movie_id}").status_code == 404


def test_missing_movie_returns_404(client):
    for response in (
        client.get("/movies/99"),
        client.put("/movies/99", json=full_update()),
        client.delete("/movies/99"),
    ):
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "movie_not_found"