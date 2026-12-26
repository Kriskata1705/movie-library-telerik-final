# Technical Document: Movie Library API

## 1. Architecture

The application is split into layers, and each one has a single responsibility:

```
router -> service -> repository -> SQLite
             |
             +-> client -> OMDb API
```

Routers handle HTTP, services contain the logic, repositories contain only SQL, and the client is the only place that knows how OMDb works. Services raise custom exceptions such as `MovieNotFoundError` and know nothing about HTTP. The handlers in `errors.py` turn every error into the same JSON format.

SQL is written by hand. Values are always passed as parameters, which prevents SQL injection. `ORDER BY` cannot be a parameter, so the sort option only selects one of a few fixed strings.

## 2. External rating API

The project uses **OMDb**. It can search directly by title and returns the IMDb rating in one request. TMDB was the main alternative, but its search returns a list of results from which the right movie must be chosen.

If the release year is known, it is sent together with the title. This avoids saving the rating of another movie with the same name. The trade-off is that a year different from the one in OMDb gives `not_found`. A missing rating was preferred over a wrong one.

## 3. Authentication and authorization

**Authentication** uses JWT. Passwords are hashed with bcrypt, which is intentionally slow and adds a random salt. After a successful login the client receives a token signed with HS256. It contains only the user id and the expiration time and is valid for 30 minutes.

**Authorization** uses FastAPI dependencies:

- `get_current_user` checks the token and loads the user from the database. It protects every movie endpoint and returns `401` on failure.
- `require_admin` depends on it and checks the role. It protects `POST`, `PUT` and `DELETE` and returns `403` on failure.

The role is read from the database and not from the token, so a role change takes effect immediately. The cost is one extra query per request.

Public registration always creates a `USER`. An `ADMIN` can be created only from the terminal with `create_admin.py`.

## 4. Asynchronous enrichment

1. The movie is saved with an empty rating and status `pending`.
2. The lookup is scheduled with FastAPI `BackgroundTasks`.
3. The client receives `201` with the new movie.
4. The background task calls OMDb and updates the movie.

The task is a regular `def` function, so FastAPI runs it in a separate thread. Waiting for OMDb does not block other requests. The rest of the API is synchronous, as the assignment recommends.

**Failure handling.** The request to OMDb has a 5 second timeout. Timeouts, network errors, a wrong key, an exceeded limit and an unexpected response all lead to status `failed`. The movie itself is already saved and is not affected.

**Race conditions.** An admin may edit or delete the movie before the task finishes. The update therefore changes only a movie that is still `pending`, so a rating set by hand is never overwritten.

## 5. Decisions and trade-offs

| Decision | Benefit | Cost |
|---|---|---|
| `BackgroundTasks` instead of a queue such as Celery | No extra infrastructure | A task is lost if the server stops, and there are no automatic retries |
| SQLite | No separate server, easy to test | Not suitable for many parallel writes |
| Query helpers that open a connection per query | Simple repositories | Several queries cannot share one transaction |
| Stateless JWT | No sessions to store | A single token cannot be revoked before it expires |
| `enrichment_status` column | Explains why a rating is missing | One more field to maintain |

## 6. Known limitations

- There is no limit on login attempts.
- Changing the title with `PUT` does not start a new lookup.
- The title filter ignores letter case only for Latin letters.
- The movie list has no pagination.

## 7. Testing

The tests cover CRUD, validation, authentication, roles, error responses and enrichment, including timeouts and invalid OMDb answers. Each test uses its own temporary database, and calls to OMDb are replaced with fakes.