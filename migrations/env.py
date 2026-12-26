
"""
Alembic Environment Configuration.

Responsibilities:
    1. Connect Alembic with the application database engine.
    2. Register SQLAlchemy model metadata.
    3. Support offline migrations.
    4. Support online migrations.
    5. Detect database column type changes.
"""

from logging.config import fileConfig

from alembic import context

from app.database.base import Base
from app.database.connection import engine
from app.models.product import Product  # noqa: F401


# --------------------------------------------------
# 1. Load Alembic Configuration
# --------------------------------------------------

config = context.config


# --------------------------------------------------
# 2. Configure Logging
# --------------------------------------------------

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# --------------------------------------------------
# 3. Register SQLAlchemy Model Metadata
# --------------------------------------------------

# Product is imported above to register its table.
# Base.metadata contains the registered SQLAlchemy tables.
target_metadata = Base.metadata


# --------------------------------------------------
# 4. Run Offline Migrations
# --------------------------------------------------

def run_migrations_offline() -> None:
    """Generate migration SQL without opening a database connection."""

    context.configure(
        url=engine.url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


# --------------------------------------------------
# 5. Run Online Migrations
# --------------------------------------------------

def run_migrations_online() -> None:
    """Run migrations using the application's database engine."""

    with engine.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


# --------------------------------------------------
# 6. Select Migration Execution Mode
# --------------------------------------------------

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
