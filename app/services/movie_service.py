from app.errors import MovieNotFoundError
from app.repositories import movie_repository
from app.models.movie import MovieCreate, MovieUpdate


def _not_found(movie_id: int) -> MovieNotFoundError:
    return MovieNotFoundError(f"Movie with id {movie_id} does not exist")


def get_movie(movie_id: int) -> dict:
    row = movie_repository.get_by_id(movie_id)
    if not row:
        raise _not_found(movie_id)
    return dict(row)


def list_movies(title: str | None, sort: str | None):
    return [dict(row) for row in movie_repository.get_all(title, sort)]


def create_movie(movie: MovieCreate) -> dict:
    movie_id = movie_repository.create(movie)
    return get_movie(movie_id)


def update_movie(movie_id: int, movie: MovieUpdate) -> dict:
    if not movie_repository.update(movie_id, movie):
        raise _not_found(movie_id)
    return get_movie(movie_id)


def delete_movie(movie_id: int) -> None:
    if not movie_repository.delete(movie_id):
        raise _not_found(movie_id)