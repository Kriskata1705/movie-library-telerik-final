import sqlite3

from app.database import insert_query, read_query, update_query
from app.models.movie import MovieCreate, MovieUpdate

# ORDER BY cannot be a "?" parameter, so only these fixed strings are allowed
SORT_OPTIONS = {
    None: "id",
    "rating_asc": "rating IS NULL, rating ASC, id",
    "rating_desc": "rating IS NULL, rating DESC, id",
}


def create(movie: MovieCreate) -> int:
    return insert_query(
        "INSERT INTO movies (title, director, release_year) VALUES (?, ?, ?)",
        (movie.title, movie.director, movie.release_year),
    )


def get_by_id(movie_id: int) -> sqlite3.Row | None:
    rows = read_query("SELECT * FROM movies WHERE id = ?", (movie_id,))
    return rows[0] if rows else None


def get_all(title: str | None = None, sort: str | None = None) -> list[sqlite3.Row]:
    sql = "SELECT * FROM movies"
    params = ()
    if title:
        # Escape LIKE wildcards so "%" and "_" are searched as normal characters
        escaped = title.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        sql += " WHERE title LIKE ? ESCAPE '\\'"
        params = (f"%{escaped}%",)
    sql += f" ORDER BY {SORT_OPTIONS[sort]}"
    return read_query(sql, params)


def update(movie_id: int, movie: MovieUpdate) -> bool:
    # A manually set rating marks the movie as done
    sql = """
        UPDATE movies
        SET title = ?, director = ?, release_year = ?, rating = ?,
            enrichment_status = CASE
                WHEN ? IS NOT NULL THEN 'done'
                WHEN enrichment_status = 'done' THEN 'not_found'
                ELSE enrichment_status
            END
        WHERE id = ?
    """
    params = (
        movie.title,
        movie.director,
        movie.release_year,
        movie.rating,
        movie.rating,
        movie_id,
    )
    return update_query(sql, params) == 1


def save_enrichment(movie_id: int, status: str, rating: float | None = None) -> bool:
    # Only a pending movie is changed: if an admin has already set a rating or
    # deleted the movie, no row matches and nothing is overwritten
    sql = """
        UPDATE movies
        SET rating = ?, enrichment_status = ?
        WHERE id = ? AND enrichment_status = 'pending'
    """
    return update_query(sql, (rating, status, movie_id)) == 1



def delete(movie_id: int) -> bool:
    return update_query("DELETE FROM movies WHERE id = ?", (movie_id,)) == 1


def delete_all() -> None:
    update_query("DELETE FROM movies")
    # AUTOINCREMENT remembers the last id here; without this ids would not start from 1
    update_query("DELETE FROM sqlite_sequence WHERE name = 'movies'")