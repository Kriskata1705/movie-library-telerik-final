from datetime import date
from typing import Annotated, Literal
from pydantic import AfterValidator, BaseModel, ConfigDict, Field

FIRST_FILM_YEAR = 1888

def check_year(year: int) -> int:
    # Announced movies may be a few years ahead
    latest = date.today().year + 5
    if not FIRST_FILM_YEAR <= year <= latest:
        raise ValueError(f"must be between {FIRST_FILM_YEAR} and {latest}")
    return year


# The pattern rejects the invisible NUL character, which SQLite reads as end of text
Title = Annotated[str, Field(min_length=1, max_length=200, pattern=r"^[^\x00]+$")]
Director = Annotated[str, Field(min_length=1, max_length=100)]
ReleaseYear = Annotated[int, AfterValidator(check_year)]
Rating = Annotated[float, Field(ge=0, le=10)]


class MovieInput(BaseModel):
    # Strip spaces before validating, and reject unknown fields
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class MovieCreate(MovieInput):
    title: Title
    director: Director | None = None
    release_year: ReleaseYear | None = None


class MovieUpdate(MovieInput):
    # PUT replaces the whole resource, so every field must be sent (null is allowed)
    title: Title
    director: Director | None
    release_year: ReleaseYear | None
    rating: Rating | None

class MovieResponse(BaseModel):
    id: int
    title: str
    director: str | None
    release_year: int | None
    rating: float | None
    enrichment_status: Literal["pending", "done", "not_found", "failed"]