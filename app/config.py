import os

from dotenv import load_dotenv

# Read variables from the local .env file (it is not committed to git)
load_dotenv()

# Path to the SQLite file; tests override it with a temporary one
DATABASE_PATH = os.getenv("DATABASE_PATH", "movies.db")

# Signs the JWT tokens; must be set in .env and never committed
SECRET_KEY = os.getenv("SECRET_KEY")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


# External rating API. Without a key the app still works, but ratings stay empty
OMDB_API_KEY = os.getenv("OMDB_API_KEY", "")
OMDB_URL = os.getenv("OMDB_URL", "https://www.omdbapi.com/")
OMDB_TIMEOUT_SECONDS = 5