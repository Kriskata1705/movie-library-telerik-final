# Movie Library API

A secure REST API for managing a movie catalog. When a movie is created, its IMDb rating is fetched from the OMDb API in the background.

## Features

- CRUD operations for movies, with filtering by title and sorting by rating
- Background rating lookup that does not delay the response
- JWT authentication with two roles: `ADMIN` and `USER`
- Input validation and one consistent error format
- Raw parameterized SQL, without an ORM

## Tech stack

Python, FastAPI, SQLite, Pydantic, PyJWT, bcrypt, httpx, pytest

## Getting started

The project was tested with Python 3.13.

```bash
git clone https://github.com/Kriskata1705/movie-library-telerik-final.git
cd movie-library-telerik-final
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env`:

| Variable | Description |
|---|---|
| `DATABASE_PATH` | Path to the SQLite file, `movies.db` by default |
| `SECRET_KEY` | Signs the JWT tokens, required |
| `OMDB_API_KEY` | Free key from https://www.omdbapi.com/apikey.aspx |

Generate a secret key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Create an admin and start the server:

```bash
python -m app.create_admin
fastapi dev app/main.py
```

The interactive documentation is at http://127.0.0.1:8000/docs.

To load 12 sample movies with ratings from OMDb (this deletes all current movies):

```bash
python -m app.seed_movies
```

## Authentication

1. Send `username` and `password` to `POST /auth/login`.
2. Copy `access_token` from the response.
3. In `/docs`, click **Authorize** and paste the token. Other clients send it in the `Authorization: Bearer <token>` header.

A token is valid for 30 minutes.

## Endpoints

| Method | Path | Access | Description |
|---|---|---|---|
| `POST` | `/auth/register` | Public | Create a `USER` account |
| `POST` | `/auth/login` | Public | Get an access token |
| `GET` | `/movies` | `USER`, `ADMIN` | List movies |
| `GET` | `/movies/{id}` | `USER`, `ADMIN` | Get one movie |
| `POST` | `/movies` | `ADMIN` | Create a movie and start the rating lookup |
| `PUT` | `/movies/{id}` | `ADMIN` | Replace all movie data |
| `DELETE` | `/movies/{id}` | `ADMIN` | Delete a movie |
| `GET` | `/health` | Public | Check that the server is running |

`GET /movies` accepts two optional parameters: `title` (part of the title) and `sort` (`rating_asc` or `rating_desc`).

## Rating status

| `enrichment_status` | Meaning |
|---|---|
| `pending` | The lookup has not finished yet |
| `done` | A rating is saved |
| `not_found` | OMDb has no such movie or no rating for it |
| `failed` | OMDb could not be reached or returned an error |

## Error format

```json
{
  "error": {
    "code": "movie_not_found",
    "message": "Movie with id 99 does not exist"
  }
}
```

Validation errors also include a `details` list with the invalid fields.

## Project structure

```
app/
  routers/        HTTP endpoints and status codes
  services/       business logic
  repositories/   SQL queries
  clients/        communication with OMDb
  models/         Pydantic models for input and output
  database.py     connection and query helpers
  dependencies.py authentication and role checks
  security.py     password hashing and JWT
  errors.py       custom exceptions and error responses
tests/            integration and unit tests
docs/             technical document
```

## Tests

```bash
python -m pytest -q
```

The tests use a temporary database and never call the real OMDb API.

## Documentation

Design decisions and trade-offs are described in the [technical document](docs/technical-document.md).