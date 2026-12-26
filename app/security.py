from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from app import config


def hash_password(password: str) -> str:
    # gensalt() adds a random salt; the salt is stored inside the hash
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        # bcrypt raises for passwords over 72 bytes, which can never match
        return False


def create_access_token(user_id: int) -> str:
    expires = datetime.now(timezone.utc) + timedelta(
        minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    # "sub" is the owner of the token, "exp" is when it stops being valid
    payload = {"sub": str(user_id), "exp": expires}
    return jwt.encode(payload, config.SECRET_KEY, algorithm=config.JWT_ALGORITHM)


def read_user_id(token: str) -> int | None:
    # Returns None for a fake, changed or expired token
    try:
        payload = jwt.decode(
            token,
            config.SECRET_KEY,
            algorithms=[config.JWT_ALGORITHM],
            options={"require": ["sub", "exp"]},
        )
        return int(payload["sub"])
    except (jwt.InvalidTokenError, ValueError):
        return None