from typing import Annotated, Literal
from fastapi import APIRouter, Depends, Path, status
from app.dependencies import get_current_user, require_admin
from app.models.movie import MovieCreate, MovieResponse, MovieUpdate
from app.services import movie_service

# Every movie endpoint requires a logged-in user
router = APIRouter(
    prefix="/movies", tags=["Movies"], dependencies=[Depends(get_current_user)]
)
# Added to the endpoints that change data
ADMIN_ONLY = [Depends(require_admin)]

# Upper bound is the largest integer SQLite can store
MovieId = Annotated[int, Path(ge=1, le=2**63 - 1)]


@router.post(
    "",
    response_model=MovieResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=ADMIN_ONLY,
)
def create_movie(movie: MovieCreate):
    return movie_service.create_movie(movie)


@router.get("", response_model=list[MovieResponse])
def list_movies(
    title: str | None = None,
    sort: Literal["rating_asc", "rating_desc"] | None = None,
):
    return movie_service.list_movies(title, sort)


@router.get("/{movie_id}", response_model=MovieResponse)
def get_movie(movie_id: MovieId):
    return movie_service.get_movie(movie_id)


@router.put("/{movie_id}", response_model=MovieResponse, dependencies=ADMIN_ONLY)
def update_movie(movie_id: MovieId, movie: MovieUpdate):
    return movie_service.update_movie(movie_id, movie)


@router.delete(
    "/{movie_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=ADMIN_ONLY,
)
def delete_movie(movie_id: MovieId) -> None:
    movie_service.delete_movie(movie_id)