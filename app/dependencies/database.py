"""
Database Dependencies

Provides reusable database session dependencies
for FastAPI endpoints.
"""

from collections.abc import Generator

from sqlalchemy.orm import Session

from app.database.connection import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    Create and provide a database session.

    The session is closed after the request finishes.
    """

    # Create a new database session.
    db = SessionLocal()

    try:
        # Provide the session to the API endpoint.
        yield db

    finally:
        # Close the session after request processing.
        db.close()
        