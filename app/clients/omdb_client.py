import httpx
from app import config


class OmdbError(Exception):
    # OMDb could not give an answer: timeout, no network, wrong key, daily limit
    pass


def fetch_rating(title: str, release_year: int | None = None) -> float | None:
    # Returns the IMDb rating, or None if OMDb has no such movie or no rating for it
    params = {"apikey": config.OMDB_API_KEY, "t": title, "type": "movie"}
    if release_year is not None:
        # The year separates movies with the same title
        params["y"] = release_year

    try:
        response = httpx.get(
            config.OMDB_URL, params=params, timeout=config.OMDB_TIMEOUT_SECONDS
        )
    except httpx.RequestError as error:
        # Only the error type is kept, so the API key can never reach the logs
        raise OmdbError(type(error).__name__) from None

    if response.status_code != 200:
        raise OmdbError(f"HTTP status {response.status_code}")
    return _parse_rating(response)


def _parse_rating(response: httpx.Response) -> float | None:
    try:
        data = response.json()
        # OMDb answers with status 200 even when the movie does not exist
        if data["Response"] == "False":
            if data["Error"] == "Movie not found!":
                return None
            raise OmdbError(data["Error"])
        if data["imdbRating"] == "N/A":
            return None
        rating = float(data["imdbRating"])
    except (ValueError, KeyError, TypeError):
        raise OmdbError("Unexpected response format") from None

    if not 0 <= rating <= 10:
        raise OmdbError("Rating out of range")
    return rating