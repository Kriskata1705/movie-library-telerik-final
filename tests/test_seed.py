from app import seed_movies


def test_seed_replaces_movies_and_keeps_users(client):
    client.post("/movies", json={"title": "Old movie"})

    seed_movies.seed()

    # The admin token still works, so users were not deleted
    movies = client.get("/movies").json()
    assert len(movies) == len(seed_movies.MOVIES)
    assert movies[0]["id"] == 1
    assert "Old movie" not in [movie["title"] for movie in movies]