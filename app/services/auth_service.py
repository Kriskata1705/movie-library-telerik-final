import sqlite3
from app import security
from app.errors import UnauthorizedError, UsernameTakenError
from app.repositories import user_repository

# Checked when the username does not exist, so both failures take similar time
DUMMY_HASH = security.hash_password("not-a-real-password")


def register(username: str, password: str, role: str = "USER") -> dict:
    password_hash = security.hash_password(password)
    try:
        user_id = user_repository.create(username, password_hash, role)
    except sqlite3.IntegrityError:
        # The UNIQUE constraint decides, so two parallel requests cannot both win
        raise UsernameTakenError(f"Username '{username}' is already taken")
    return dict(user_repository.get_by_id(user_id))


def login(username: str, password: str) -> str:
    user = user_repository.get_by_username(username)
    password_hash = user["password_hash"] if user else DUMMY_HASH
    is_valid = security.verify_password(password, password_hash)

    if not user or not is_valid:
        # Same message for both cases, so usernames cannot be guessed
        raise UnauthorizedError("Wrong username or password")
    return security.create_access_token(user["id"])