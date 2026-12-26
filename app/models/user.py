from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserRegister(BaseModel):
    # "forbid" rejects extra fields, so nobody can send "role": "ADMIN"
    model_config = ConfigDict(extra="forbid")
    username: str = Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_]+$")
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def check_password_bytes(cls, password: str) -> str:
        # bcrypt reads at most 72 bytes; a Cyrillic letter takes 2 bytes
        if len(password.encode("utf-8")) > 72:
            raise ValueError("must be at most 72 bytes")
        return password


class UserResponse(BaseModel):
    # The password hash is not listed here, so it is never returned
    id: int
    username: str
    role: Literal["ADMIN", "USER"]


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"