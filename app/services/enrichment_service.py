import logging
from app.clients import omdb_client
from app.clients.omdb_client import OmdbError
from app.repositories import movie_repository

logger = logging.getLogger(__name__)


def enrich_movie(movie_id: int, title: str, release_year: int | None) -> None:
    # Runs in the background after the response, so errors are saved as a status
    # instead of being returned to the client
    try:
        rating = omdb_client.fetch_rating(title, release_year)
    except OmdbError as error:
        logger.warning("Rating lookup failed for movie %s: %s", movie_id, error)
        movie_repository.save_enrichment(movie_id, "failed")
        return

    status = "not_found" if rating is None else "done"
    movie_repository.save_enrichment(movie_id, status, rating)