"""
Pytest configuration and reusable fixtures.

This module configures an isolated PostgreSQL test database
and provides reusable database sessions and TestClient instances.
"""

import os
from collections.abc import Generator

import pytest
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import URL, create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.database.base import Base
from app.dependencies.database import get_db
from app.main import app
from app.models.product import Product


# --------------------------------------------------
# 1. Load environment variables
# --------------------------------------------------

load_dotenv()


# --------------------------------------------------
# 2. Read test database configuration
# --------------------------------------------------

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_TEST_NAME = os.getenv("DB_TEST_NAME")

DB_NAME = os.getenv("DB_NAME")


# --------------------------------------------------
# 3. Validate database configuration
# --------------------------------------------------

if not all([DB_HOST, DB_USER, DB_PASSWORD, DB_TEST_NAME]):
    raise RuntimeError(
        "Test database configuration is incomplete. "
        "Check your .env file."
    )

if DB_TEST_NAME == DB_NAME:
    raise RuntimeError(
        "Test database must be different from development database."
    )


# --------------------------------------------------
# 4. Create test database URL
# --------------------------------------------------

TEST_DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_TEST_NAME,
)


# --------------------------------------------------
# 5. Create test database engine
# --------------------------------------------------

test_engine = create_engine(
    TEST_DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
)


# --------------------------------------------------
# 6. Create test session factory
# --------------------------------------------------

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    expire_on_commit=False,
)


# --------------------------------------------------
# 7. Database engine fixture
# --------------------------------------------------

@pytest.fixture(scope="session")
def test_db_engine() -> Generator[Engine, None, None]:
    """
    Create test database tables once per test session.

    Drop the tables when the complete test session finishes.
    """

    Base.metadata.create_all(bind=test_engine)

    yield test_engine

    Base.metadata.drop_all(bind=test_engine)

    test_engine.dispose()


# --------------------------------------------------
# 8. Database session fixture
# --------------------------------------------------

@pytest.fixture()
def db_session(
    test_db_engine: Engine,
) -> Generator[Session, None, None]:
    """
    Provide an isolated database session for each test.

    A transaction is rolled back after each test.
    """

    # Open database connection.
    connection = test_db_engine.connect()

    # Start transaction.
    transaction = connection.begin()

    # Create session using the existing connection.
    db = TestingSessionLocal(
        bind=connection,
        join_transaction_mode="create_savepoint",
    )

    try:
        yield db

    finally:
        # Close session.
        db.close()

        # Roll back test changes.
        if transaction.is_active:
            transaction.rollback()

        # Close connection.
        connection.close()


# --------------------------------------------------
# 9. FastAPI test client fixture
# --------------------------------------------------

@pytest.fixture()
def client(
    db_session: Session,
) -> Generator[TestClient, None, None]:
    """
    Provide TestClient using the test database session.
    """

    # Override production database dependency.
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        # Remove dependency override after testing.
        app.dependency_overrides.clear()
        