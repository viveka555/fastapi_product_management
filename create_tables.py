"""
Database Table Initialization

Creates database tables defined by SQLAlchemy ORM models.
"""

from app.database.connection import engine
from app.database.base import Base

# Import models so SQLAlchemy registers their table definitions.
from app.models.product import Product


# Create all tables registered with Base.metadata.
Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")