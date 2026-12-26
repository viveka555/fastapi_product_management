"""
Product ORM Model

Defines the structure of the products table
in the PostgreSQL database.
"""

from decimal import Decimal

from sqlalchemy import CheckConstraint, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base
from sqlalchemy import Identity

class Product(Base):
    """
    SQLAlchemy ORM model representing a product.
    """

    # Name of the PostgreSQL table.
    __tablename__ = "products"

    # Database constraints.
    __table_args__ = (
        CheckConstraint(
            "price > 0",
            name="check_product_price_positive",
        ),
        CheckConstraint(
            "quantity >= 0",
            name="check_product_quantity_non_negative",
        ),
    )

    # Primary key.
    product_id: Mapped[int] = mapped_column(
        Integer,
        Identity(always=False),
        primary_key=True,
    )

    # Product name.
    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    # Product price.
    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    # Available product quantity.
    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
