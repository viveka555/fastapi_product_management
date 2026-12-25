"""
Database Table Creation Script.

Creates all database tables registered with SQLAlchemy Base metadata.
Existing tables and their records are not deleted.
"""

from app.database.base import Base
from app.database.connection import engine
from app.models.product import Product  # Register Product model


def create_tables() -> None:
    """Create database tables that do not already exist."""

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully.")


if __name__ == "__main__":
    try:
        create_tables()
    finally:
        engine.dispose()
        