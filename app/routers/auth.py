from typing import Annotated
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from app.models.user import TokenResponse, UserRegister, UserResponse
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
def register(user: UserRegister):
    # The role is not taken from the request: everyone registers as USER
    return auth_service.register(user.username, user.password)


@router.post("/login", response_model=TokenResponse)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    # Form data (not JSON) is what the OAuth2 standard expects
    token = auth_service.login(form.username, form.password)
    return TokenResponse(access_token=token)