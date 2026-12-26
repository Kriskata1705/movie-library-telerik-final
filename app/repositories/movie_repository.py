import sqlite3
from app.schemas.movie import MovieCreate, MovieUpdate

# ORDER BY cannot be a "?" parameter, so only these fixed strings are allowed
SORT_OPTIONS = {
    None: "id",
    "rating_asc": "rating IS NULL, rating ASC, id",
    "rating_desc": "rating IS NULL, rating DESC, id",
}

def create(conn: sqlite3.Connection, movie: MovieCreate) -> int:
    # "with conn" commits on success and rolls back on error
    with conn:
        cursor = conn.execute(
            "INSERT INTO movies (title, director, release_year) VALUES (?, ?, ?)",
            (movie.title, movie.director, movie.release_year),
        )
    return cursor.lastrowid


def get_by_id(conn: sqlite3.Connection, movie_id: int) -> sqlite3.Row | None:
    return conn.execute("SELECT * FROM movies WHERE id = ?", (movie_id,)).fetchone()


def get_all(
    conn: sqlite3.Connection, title: str | None = None, sort: str | None = None
) -> list[sqlite3.Row]:
    sql = "SELECT * FROM movies"
    params = []
    if title:
        # Escape LIKE wildcards so "%" and "_" are searched as normal characters
        escaped = title.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        sql += " WHERE title LIKE ? ESCAPE '\\'"
        params.append(f"%{escaped}%")
    sql += f" ORDER BY {SORT_OPTIONS[sort]}"
    return conn.execute(sql, params).fetchall()



def update(conn: sqlite3.Connection, movie_id: int, movie: MovieUpdate) -> bool:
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
    with conn:
        cursor = conn.execute(sql, params)
    return cursor.rowcount == 1



def delete(conn: sqlite3.Connection, movie_id: int) -> bool:
    with conn:
        cursor = conn.execute("DELETE FROM movies WHERE id = ?", (movie_id,))
    return cursor.rowcount == 1