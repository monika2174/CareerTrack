
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_db_connection():
    try:
        database_url = os.getenv("DATABASE_URL")

        if not database_url:
            raise ValueError("DATABASE_URL is not configured")

        connection = psycopg2.connect(
            database_url,
            cursor_factory=RealDictCursor,
            sslmode="require"
        )

        return connection

    except psycopg2.Error as error:
        print("Database connection error:", error)
        raise
