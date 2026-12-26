import sqlite3
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, status

from app.database import get_db
from app.schemas.movie import MovieCreate, MovieResponse, MovieUpdate
from app.services import movie_service

router = APIRouter(prefix="/movies", tags=["Movies"])

# Reusable types for dependency injection and path validation
Database = Annotated[sqlite3.Connection, Depends(get_db)]
# Upper bound is the largest integer SQLite can store
MovieId = Annotated[int, Path(ge=1, le=2**63 - 1)]


@router.post("", response_model=MovieResponse, status_code=status.HTTP_201_CREATED)
def create_movie(movie: MovieCreate, conn: Database):
    return movie_service.create_movie(conn, movie)


@router.get("", response_model=list[MovieResponse])
def list_movies(
    conn: Database,
    title: str | None = None,
    sort: Literal["rating_asc", "rating_desc"] | None = None,
):
    return movie_service.list_movies(conn, title, sort)


@router.get("/{movie_id}", response_model=MovieResponse)
def get_movie(movie_id: MovieId, conn: Database):
    return movie_service.get_movie(conn, movie_id)


@router.put("/{movie_id}", response_model=MovieResponse)
def update_movie(movie_id: MovieId, movie: MovieUpdate, conn: Database):
    return movie_service.update_movie(conn, movie_id, movie)


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie(movie_id: MovieId, conn: Database):
    movie_service.delete_movie(conn, movie_id)