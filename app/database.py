import sqlite3
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path
from app import config


SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def connect() -> sqlite3.Connection:
    # FastAPI may run the dependency and the endpoint in different threads,
    # so the same-thread check is disabled. Each request has its own connection.
    conn = sqlite3.connect(config.DATABASE_PATH, check_same_thread=False)
    # Lets us read columns by name: row["title"]
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    # closing() closes the connection; SQLite's own "with" only handles transactions
    with closing(connect()) as conn:
        conn.executescript(SCHEMA_PATH.read_text())


def get_db() -> Iterator[sqlite3.Connection]:
    # FastAPI dependency: one connection per request, closed afterwards
    conn = connect() #1.before the request is handled
    try:
        yield conn  #2.the endpoint uses the connection here
    finally:
        conn.close()  #3.runs afterwards, even if the endpoint failed