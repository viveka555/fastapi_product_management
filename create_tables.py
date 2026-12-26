"""
Database Table Initialization

Creates database tables defined by SQLAlchemy ORM models.
"""

from app.database.connection import engine
from app.database.base import Base

# Import models so SQLAlchemy registers their table definitions.
from app.models.product import Product
from app.models.user import User

from app.models.refresh_token import RefreshToken



# Create all tables registered with Base.metadata.

def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully")


if __name__ == "__main__":
    create_tables()