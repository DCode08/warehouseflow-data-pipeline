
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")


# Create PostgreSQL database engine
def get_engine():

    database_url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5433")),
        database=os.getenv("DB_NAME")
    )

    return create_engine(
        database_url,
        pool_pre_ping=True
    )


# Test database connection
def test_connection():

    engine = get_engine()

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        current_database(),
                        current_user,
                        inet_server_port();
                """)
            )

            database, username, port = result.one()

            print("=" * 45)
            print("WAREHOUSEFLOW DATABASE CONNECTION")
            print("=" * 45)

            print("Connection status: SUCCESS")
            print("Database:", database)
            print("Username:", username)
            print("Port:", port)

    except Exception as error:

        print("Database connection failed!")
        print(error)
        raise

    finally:

        engine.dispose()


if __name__ == "__main__":

    test_connection()
