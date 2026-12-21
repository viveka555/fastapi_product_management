
"""
Database Unit Tests

Tests the SQLAlchemy database configuration.
"""

from sqlalchemy import Engine

from app.database.connection import engine


def test_engine_is_created() -> None:
    """Verify that the SQLAlchemy engine is created."""

    assert isinstance(engine, Engine)


def test_engine_uses_postgresql() -> None:
    """Verify that PostgreSQL is configured as the database."""

    assert engine.dialect.name == "postgresql"


def test_engine_uses_psycopg_driver() -> None:
    """Verify that Psycopg is configured as the driver."""

    assert engine.dialect.driver == "psycopg"


def test_database_connection() -> None:
    """Verify that the application can connect to PostgreSQL."""

    with engine.connect() as connection:

        result = connection.exec_driver_sql(
            "SELECT 1"
        )

        assert result.scalar_one() == 1
