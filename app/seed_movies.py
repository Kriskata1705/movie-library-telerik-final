from app.database import init_db
from app.models.movie import MovieCreate
from app.repositories import movie_repository
from app.services import enrichment_service, movie_service

MOVIES = [
    ("The Shawshank Redemption", "Frank Darabont", 1994),
    ("The Godfather", "Francis Ford Coppola", 1972),
    ("The Dark Knight", "Christopher Nolan", 2008),
    ("Pulp Fiction", "Quentin Tarantino", 1994),
    ("Fight Club", "David Fincher", 1999),
    ("Goodfellas", "Martin Scorsese", 1990),
    ("Interstellar", "Christopher Nolan", 2014),
    ("Gladiator", "Ridley Scott", 2000),
    ("Alien", "Ridley Scott", 1979),
    ("Heat", "Michael Mann", 1995),
    ("Parasite", "Bong Joon Ho", 2019),
    ("The Matrix", "Lana Wachowski, Lilly Wachowski", 1999),
]


def seed() -> None:
    # Replaces all movies; users are not touched
    movie_repository.delete_all()
    for title, director, year in MOVIES:
        movie = movie_service.create_movie(
            MovieCreate(title=title, director=director, release_year=year)
        )
        # A script has no client waiting, so the lookup runs directly
        enrichment_service.enrich_movie(movie["id"], title, year)
        saved = movie_service.get_movie(movie["id"])
        print(f"{title}: {saved['rating']} ({saved['enrichment_status']})")


def main() -> None:
    init_db()
    if input("This deletes ALL current movies. Type yes to continue: ") == "yes":
        seed()
    else:
        print("Cancelled")


if __name__ == "__main__":
    main()