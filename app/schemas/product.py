
"""
Product Schemas Module

Defines Pydantic models used for product data validation.

Schemas:
    1. CreateProduct  - Validates incoming product creation requests.
    2. ProductOut     - Defines the structure of product responses.
    3. ProductUpdate  - Validates partial product update requests.
"""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# ==================================================
# 1. CREATE PRODUCT SCHEMA
# ==================================================

class CreateProduct(BaseModel):
    """Validate incoming product creation requests."""

    product_id: int | None = Field(
        default=None,
        description="Optional client product ID; ignored by the API",
    )

    name: str = Field(
        min_length=1,
        max_length=150,
        description="Name of the product",
    )

    price: Decimal = Field(
        gt=0,
        max_digits=10,
        decimal_places=2,
        description="Product price must be greater than zero",
    )

    quantity: int = Field(
        ge=0,
        description="Available product quantity",
    )


# ==================================================
# 2. PRODUCT RESPONSE SCHEMA
# ==================================================

class ProductOut(BaseModel):
    """Define the structure of product API responses."""

    model_config = ConfigDict(from_attributes=True)

    product_id: int
    name: str
    price: float
    quantity: int


# ==================================================
# 3. PARTIAL PRODUCT UPDATE SCHEMA
# ==================================================

class ProductUpdate(BaseModel):
    """Validate partial product update requests."""

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=150,
        description="Updated product name",
    )

    price: Decimal | None = Field(
        default=None,
        gt=0,
        max_digits=10,
        decimal_places=2,
        description="Updated product price",
    )

    quantity: int | None = Field(
        default=None,
        ge=0,
        description="Updated product quantity",
    )
