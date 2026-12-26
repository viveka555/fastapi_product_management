
"""
Product ORM Model

Defines the Product table and its columns
in the PostgreSQL database.
"""

from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    Integer,
    Numeric,
    Sequence,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Product(Base):
    """SQLAlchemy ORM model representing a product."""

    __tablename__ = "products"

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

    # Primary key using an explicit PostgreSQL sequence.
    product_id: Mapped[int] = mapped_column(
        Integer,
        Sequence("products_product_id_seq"),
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
