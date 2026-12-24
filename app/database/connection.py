"""
Database Connection Module

Responsibilities:
    1. Load database configuration.
    2. Create SQLAlchemy database engine.
    3. Configure database sessions.
    4. Provide a reusable session factory.
"""

# --------------------------------------------------
# 1. Import Required Modules
# --------------------------------------------------

import os

from dotenv import load_dotenv

from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker


# --------------------------------------------------
# 2. Load Environment Variables
# --------------------------------------------------

# Load variables from the project's .env file
load_dotenv()


# --------------------------------------------------
# 3. Read Database Configuration
# --------------------------------------------------

DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
APP_ENV = os.getenv("APP_ENV", "development").lower()
DB_NAME = (
    os.getenv("DB_TEST_NAME")
    if APP_ENV in {"test", "testing"}
    else os.getenv("DB_NAME")
)
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")


# --------------------------------------------------
# 4. Validate Database Configuration
# --------------------------------------------------

# Check whether required environment variables exist
if not all([DB_HOST, DB_NAME, DB_USER, DB_PASSWORD]):

    raise RuntimeError(
        "Database configuration is incomplete. "
        "Check your .env file."
    )


# --------------------------------------------------
# 5. Create Database URL
# --------------------------------------------------

# URL.create safely handles special characters
# in database usernames and passwords.

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)


# --------------------------------------------------
# 6. Create SQLAlchemy Engine
# --------------------------------------------------

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True
)


# --------------------------------------------------
# 7. Create Database Session Factory
# --------------------------------------------------

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False
)