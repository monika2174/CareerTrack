
import mysql.connector
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()


def get_db_connection():
    try:
        db_port = int(os.getenv("DB_PORT", "3306"))
        connect_kwargs = {
            "host": os.getenv("DB_HOST"),
            "port": db_port,
            "user": os.getenv("DB_USER"),
            "password": os.getenv("DB_PASSWORD"),
            "database": os.getenv("DB_NAME"),
        }

        ssl_disabled = os.getenv("DB_SSL_DISABLED", "").strip().lower()
        if ssl_disabled in ("1", "true", "yes"):
            connect_kwargs["ssl_disabled"] = True

        connection = mysql.connector.connect(**connect_kwargs)

        return connection

    except mysql.connector.Error as error:
        print("Database connection error:", error)
        raise
