from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import init_db
from app.errors import register_error_handlers
from app.routers import movies


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once at startup: create the tables if they do not exist
    init_db()
    yield


app = FastAPI(title="Movie Library API", lifespan=lifespan)
register_error_handlers(app)
app.include_router(movies.router)


@app.get("/health", tags=["System"])
def health():
    return {"status": "ok"}