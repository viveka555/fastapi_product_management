
"""
Database Connection Module

Responsibilities:
    1. Load database configuration.
    2. Validate database settings.
    3. Create SQLAlchemy database engine.
    4. Configure database sessions.
    5. Provide a reusable session factory.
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

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

# Main development database
DB_NAME = os.getenv("DB_NAME")

# PostgreSQL credentials
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Separate test database name
DB_TEST_NAME = os.getenv("DB_TEST_NAME")


# --------------------------------------------------
# 3. Validate Database Configuration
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
# 4. Validate Database Port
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
# 5. Create Development Database URL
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
# 6. Create SQLAlchemy Engine
# --------------------------------------------------

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
)


# --------------------------------------------------
# 7. Create Database Session Factory
# --------------------------------------------------

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)
