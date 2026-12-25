
"""
Product Dependencies Module

This module contains reusable dependencies for product APIs.

Dependencies:
    1. get_price_range()
    2. product_filter()
    3. get_product_resource()

Concepts:
    - Query parameter validation
    - Nested dependencies
    - Yield dependencies
"""

from collections.abc import Generator
from decimal import Decimal
from typing import Any

from fastapi import Depends, HTTPException, Query, status


# ==================================================
# 1. PRICE RANGE DEPENDENCY
# ==================================================

def get_price_range(
    min_price: Decimal | None = Query(
        default=None,
        gt=0,
        description="Minimum product price",
    ),
    max_price: Decimal | None = Query(
        default=None,
        gt=0,
        description="Maximum product price",
    ),
) -> dict[str, Decimal | None]:
    """
    Validate minimum and maximum product prices.

    Returns:
        Dictionary containing validated price filters.
    """

    # Check whether minimum price exceeds maximum price.
    if (
        min_price is not None
        and max_price is not None
        and min_price > max_price
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Minimum price cannot exceed maximum price",
        )

    # Return validated price filters.
    return {
        "min_price": min_price,
        "max_price": max_price,
    }


# ==================================================
# 2. PRODUCT FILTER DEPENDENCY
# ==================================================

def product_filter(
    price_filters: dict[str, Decimal | None] = Depends(
        get_price_range
    ),
    keyword: str | None = Query(
        default=None,
        min_length=1,
        description="Search products by name",
    ),
) -> dict[str, Any]:
    """
    Combine keyword and price filters.

    Nested dependency:

        product_filter()
                |
                +---- get_price_range()

    Returns:
        Dictionary containing all product filters.
    """

    # Combine keyword and price filters.
    filters = {
        "keyword": keyword,
        "min_price": price_filters["min_price"],
        "max_price": price_filters["max_price"],
    }

    return filters


# ==================================================
# 3. YIELD DEPENDENCY
# ==================================================

def get_product_resource() -> Generator[dict[str, str], None, None]:
    """
    Demonstrate resource management using yield.

    Lifecycle:
        1. Acquire resource.
        2. Provide resource to endpoint.
        3. Execute endpoint logic.
        4. Clean up resource after request.

    Note:
        This is a learning example.
        Database session management is implemented
        separately in app/dependencies/database.py.
    """

    # Step 1: Acquire resource.
    resource = {
        "service": "Product Management Service",
        "status": "active",
    }

    print("Resource acquired")

    try:
        # Step 2: Provide resource to the endpoint.
        yield resource

    finally:
        # Step 3: Clean up the resource.
        print("Resource cleanup completed")
