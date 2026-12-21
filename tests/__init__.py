"""
Database Connection Test

Verifies connectivity between SQLAlchemy and PostgreSQL.
"""

from sqlalchemy import text

from app.database.connection import engine


def test_database_connection() -> None:
    """Verify that PostgreSQL is accessible."""

    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT version()")
            )

            database_version = result.scalar()

            print("\nDatabase connection successful!")
            print(database_version)

    finally:
        engine.dispose()


if __name__ == "__main__":
    test_database_connection()