# """
# Database Table Initialization

# Creates database tables defined by SQLAlchemy ORM models.
# """

# from app.database.connection import engine
# from app.database.base import Base

# # Import models so SQLAlchemy registers their table definitions.
# from app.models.product import Product


# # Create all tables registered with Base.metadata.
# Base.metadata.create_all(bind=engine)

# print("Database tables created successfully!")


"""
Create database tables for Product Management.
"""

from app.database.base import Base
from app.database.connection import engine
from app.models.product import Product


def create_tables():
    print("Creating database tables...")

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")


if __name__ == "__main__":
    try:
        create_tables()
    finally:
        engine.dispose()
