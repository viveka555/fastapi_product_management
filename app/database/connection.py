
"""
Database Connection Module

Responsibilities:
    1. Load database configuration.
    2. Identify the application environment.
    3. Select the appropriate database.
    4. Validate database settings.
    5. Create SQLAlchemy database engine.
    6. Configure database sessions.
    7. Provide a reusable session factory.
"""

import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import sessionmaker


# --------------------------------------------------
# 1. Load Environment Variables
# --------------------------------------------------

load_dotenv()


# --------------------------------------------------
# 2. Read Database Configuration
# --------------------------------------------------

# Database host and port.
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

# Identify the current application environment.
APP_ENV = os.getenv("APP_ENV", "development").lower()

# Read development and testing database names.
DEVELOPMENT_DB_NAME = os.getenv("DB_NAME")
TEST_DB_NAME = os.getenv("DB_TEST_NAME")

# Define supported application environments.
VALID_ENVIRONMENTS = {
    "development",
    "test",
    "testing",
    "migration_test",
}

# Validate the application environment.
if APP_ENV not in VALID_ENVIRONMENTS:
    raise RuntimeError(
        f"Unsupported APP_ENV: {APP_ENV}. "
        f"Expected one of: {', '.join(sorted(VALID_ENVIRONMENTS))}"
    )
if APP_ENV == "migration_test":
    DB_NAME = os.getenv("DB_MIGRATION_TEST_NAME")
elif APP_ENV in {"test", "testing"}:
    DB_NAME = TEST_DB_NAME
else:
    DB_NAME = DEVELOPMENT_DB_NAME

# PostgreSQL credentials.
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


# --------------------------------------------------
# 3. Select Database Based on Environment
# --------------------------------------------------

if APP_ENV in {"test", "testing"}:
    DB_NAME = TEST_DB_NAME
else:
    DB_NAME = DEVELOPMENT_DB_NAME




# --------------------------------------------------
# 4. Validate Database Configuration
# --------------------------------------------------

required_settings = {
    "DB_HOST": DB_HOST,
    "DB_NAME": DB_NAME,
    "DB_USER": DB_USER,
    "DB_PASSWORD": DB_PASSWORD,
}

missing_settings = [
    key
    for key, value in required_settings.items()
    if not value or not value.strip()
]

if missing_settings:
    raise RuntimeError(
        "Database configuration is incomplete. "
        f"Missing settings: {', '.join(missing_settings)}"
    )


# --------------------------------------------------
# 5. Validate Database Port
# --------------------------------------------------

try:
    DB_PORT = int(DB_PORT)

except ValueError as exc:
    raise RuntimeError(
        "DB_PORT must be a valid integer."
    ) from exc

if not 1 <= DB_PORT <= 65535:
    raise RuntimeError(
        "DB_PORT must be between 1 and 65535."
    )


# --------------------------------------------------
# 6. Create Database URL
# --------------------------------------------------

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME,
)


# --------------------------------------------------
# 7. Create SQLAlchemy Engine
# --------------------------------------------------

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
)


# --------------------------------------------------
# 8. Create Database Session Factory
# --------------------------------------------------

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)
