import sqlite3
from contextlib import closing
from pathlib import Path
from app import config

SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DATABASE_PATH)
    # Lets us read columns by name: row["title"]
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    # closing() closes the connection; SQLite's own "with" only handles transactions
    with closing(connect()) as conn:
        conn.executescript(SCHEMA_PATH.read_text())


def read_query(sql: str, params: tuple = ()) -> list[sqlite3.Row]:
    # SELECT queries. Params are passed separately, never formatted into the string
    with closing(connect()) as conn:
        return conn.execute(sql, params).fetchall()


def insert_query(sql: str, params: tuple = ()) -> int:
    # INSERT queries. Returns the id of the new row
    # "with conn" commits on success and rolls back on error
    with closing(connect()) as conn, conn:
        return conn.execute(sql, params).lastrowid


def update_query(sql: str, params: tuple = ()) -> int:
    # UPDATE and DELETE queries. Returns the number of affected rows
    with closing(connect()) as conn, conn:
        return conn.execute(sql, params).rowcount