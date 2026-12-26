from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException


class AppError(Exception):
    # Base class for our own errors; subclasses set the status and code
    status_code = 400
    code = "bad_request"
    headers = None

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class MovieNotFoundError(AppError):
    status_code = 404
    code = "movie_not_found"


class UsernameTakenError(AppError):
    status_code = 409
    code = "username_taken"


class UnauthorizedError(AppError):
    # 401: we do not know who you are
    status_code = 401
    code = "unauthorized"
    headers = {"WWW-Authenticate": "Bearer"}


class ForbiddenError(AppError):
    # 403: we know who you are, but you are not allowed
    status_code = 403
    code = "forbidden"


def error_response(status_code, code, message, details=None, headers=None):
    # Every error in the API has this same shape
    body = {"error": {"code": code, "message": message}}
    if details:
        body["error"]["details"] = details
    return JSONResponse(status_code=status_code, content=body, headers=headers)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    def handle_app_error(request: Request, exc: AppError):
        return error_response(
            exc.status_code, exc.code, exc.message, headers=exc.headers
        )

    @app.exception_handler(RequestValidationError)
    def handle_validation_error(request: Request, exc: RequestValidationError):
        details = [
            {"field": ".".join(str(part) for part in e["loc"]), "message": e["msg"]}
            for e in exc.errors()
        ]
        return error_response(422, "validation_error", "Invalid input", details)

    # Covers errors raised by FastAPI itself, e.g. unknown URL or wrong method
    @app.exception_handler(HTTPException)
    def handle_http_error(request: Request, exc: HTTPException):
        return error_response(
            exc.status_code, "http_error", exc.detail, headers=exc.headers
        )

    # Any bug we did not expect: details stay in the server log, not in the response
    @app.exception_handler(Exception)
    def handle_unexpected_error(request: Request, exc: Exception):
        return error_response(500, "internal_error", "Unexpected server error")