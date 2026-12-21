"""
Product Schemas Module

This module defines Pydantic models used for product data validation.

Schemas:
    1. CreateProduct  - Validates incoming product creation requests.
    2. ProductOut     - Defines the structure of product responses.
    3. ProductUpdate  - Validates partial product update requests.

Purpose:
    Separate request validation from API endpoint logic.
"""

# --------------------------------------------------
# 1. Import Required Modules
# --------------------------------------------------

from pydantic import BaseModel, Field
from pydantic import BaseModel, ConfigDict


# ==================================================
# 2. CREATE PRODUCT SCHEMA
# ==================================================

class CreateProduct(BaseModel):
    """
    Schema for creating a new product.

    All fields are required.

    Validation rules:
        product_id: Must be an integer.
        name: Must contain at least one character.
        price: Must be greater than zero.
        quantity: Must be zero or greater.
    """

    # Unique identifier for the product
    product_id: int = Field(
        description="Unique identifier of the product"
    )

    # Product name cannot be empty
    name: str = Field(
        min_length=1,
        description="Name of the product"
    )

    # Product price must be positive
    price: float = Field(
        gt=0,
        description="Product price must be greater than zero"
    )

    # Quantity can be zero, but cannot be negative
    quantity: int = Field(
        ge=0,
        description="Available product quantity"
    )


# ==================================================
# 3. PRODUCT RESPONSE SCHEMA
# ==================================================

class ProductOut(BaseModel):
    """
    Schema for returning product information to the client.

    This schema controls the structure of API responses.

    Fields:
        product_id: Product identifier.
        name: Product name.
        price: Product price.
        quantity: Available quantity.
    """

    model_config = ConfigDict(from_attributes=True)

    product_id: int
    name: str
    price: float
    quantity: int


# ==================================================
# 4. PARTIAL PRODUCT UPDATE SCHEMA
# ==================================================

class ProductUpdate(BaseModel):
    """
    Schema for partially updating an existing product.

    All fields are optional.

    The client can update one field or multiple fields.

    Examples:

        Update only price:
            {"price": 1500}

        Update name and quantity:
            {"name": "Laptop", "quantity": 10}

    Important:
        model_dump(exclude_unset=True) is used in the PATCH
        endpoint to extract only fields supplied by the client.
    """

    # Optional product name
    name: str | None = Field(
        default=None,
        min_length=1,
        description="Updated product name"
    )

    # Optional price; if supplied, it must be greater than zero
    price: float | None = Field(
        default=None,
        gt=0,
        description="Updated product price"
    )

    # Optional quantity; if supplied, it cannot be negative
    quantity: int | None = Field(
        default=None,
        ge=0,
        description="Updated product quantity"
    )