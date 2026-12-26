from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once at startup: create the tables if they do not exist
    init_db()
    yield


app = FastAPI(title="Movie Library API", lifespan=lifespan)


@app.get("/health", tags=["System"])
def health():
    return {"status": "ok"}