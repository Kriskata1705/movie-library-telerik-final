from typing import Annotated
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app import security
from app.errors import ForbiddenError, UnauthorizedError
from app.repositories import user_repository

# Reads the "Authorization: Bearer <token>" header; /docs shows a field for the token
bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
) -> dict:
    user_id = security.read_user_id(credentials.credentials)
    # The user is loaded from the database, so a deleted user loses access
    user = user_repository.get_by_id(user_id) if user_id is not None else None
    if not user:
        raise UnauthorizedError("Invalid or expired token")
    return dict(user)


def require_admin(user: Annotated[dict, Depends(get_current_user)]) -> None:
    # Depends on get_current_user: first authentication, then authorization
    if user["role"] != "ADMIN":
        raise ForbiddenError("Admin role required")