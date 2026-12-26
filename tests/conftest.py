"""
Pytest configuration and reusable fixtures.

This module configures an isolated PostgreSQL test database
and provides reusable database sessions and TestClient instances.
"""

import os
import fakeredis
from sqlalchemy import URL, create_engine
from dotenv import load_dotenv
import pytest

from collections.abc import Generator
from fastapi.testclient import TestClient
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.database.base import Base
from app.dependencies.database import get_db
from app.dependencies.rate_limit import get_redis
from app.main import app
from app.models.product import Product
from app.models.user import User

from app.models.refresh_token import RefreshToken

from app.security.password import hash_password
from app.security.jwt import create_access_token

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

    fake_redis = fakeredis.FakeRedis(decode_responses=True)
    """
    Provide TestClient using the test database session.
    """

    # Override production database dependency.
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_redis] = lambda: fake_redis

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        # Remove dependency overrides after testing.
        app.dependency_overrides.clear()


# --------------------------------------------------
# 10. Authentication test fixtures
# --------------------------------------------------

@pytest.fixture()
def admin_user(db_session: Session) -> User:
    """Create an admin user in the test database."""

    user = User(
        full_name="Test Admin",
        email="admin@test.com",
        hashed_password=hash_password("AdminTest123!"),
        role="admin",
        is_active=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


@pytest.fixture()
def normal_user(db_session: Session) -> User:
    """Create a normal user in the test database."""

    user = User(
        full_name="Test User",
        email="user@test.com",
        hashed_password=hash_password("UserTest123!"),
        role="user",
        is_active=True,
    )

    db_session.add(user)
    db_session.flush()

    return user


@pytest.fixture()
def admin_headers(admin_user: User) -> dict[str, str]:
    """Return Authorization headers for an admin."""

    token = create_access_token(admin_user.user_id)

    return {
        "Authorization": f"Bearer {token}"
    }


@pytest.fixture()
def user_headers(normal_user: User) -> dict[str, str]:
    """Return Authorization headers for a normal user."""

    token = create_access_token(normal_user.user_id)

    return {
        "Authorization": f"Bearer {token}"
    }
