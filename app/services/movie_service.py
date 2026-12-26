import sqlite3
from app.errors import MovieNotFoundError
from app.repositories import movie_repository
from app.schemas.movie import MovieCreate, MovieUpdate


def _not_found(movie_id: int) -> MovieNotFoundError:
    return MovieNotFoundError(f"Movie with id {movie_id} does not exist")


def get_movie(conn: sqlite3.Connection, movie_id: int) -> dict:
    row = movie_repository.get_by_id(conn, movie_id)
    if not row:
        raise _not_found(movie_id)
    return dict(row)


def list_movies(conn: sqlite3.Connection, title: str | None, sort: str | None):
    return [dict(row) for row in movie_repository.get_all(conn, title, sort)]


def create_movie(conn: sqlite3.Connection, movie: MovieCreate) -> dict:
    movie_id = movie_repository.create(conn, movie)
    return get_movie(conn, movie_id)


def update_movie(conn: sqlite3.Connection, movie_id: int, movie: MovieUpdate) -> dict:
    if not movie_repository.update(conn, movie_id, movie):
        raise _not_found(movie_id)
    return get_movie(conn, movie_id)


def delete_movie(conn: sqlite3.Connection, movie_id: int) -> None:
    if not movie_repository.delete(conn, movie_id):
        raise _not_found(movie_id)

