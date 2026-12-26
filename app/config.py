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