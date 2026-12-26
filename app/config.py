import os

from dotenv import load_dotenv

# Read variables from the local .env file (it is not committed to git)
load_dotenv()

# Path to the SQLite file; tests override it with a temporary one
DATABASE_PATH = os.getenv("DATABASE_PATH", "movies.db")