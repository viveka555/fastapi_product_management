"""
Product Dependencies Module

This module contains reusable dependencies for product APIs.

Dependencies:
    1. get_price_range()
    2. product_filter()

Concept:
    Nested Dependencies
"""

from fastapi import Depends, HTTPException, Query, status


# ==================================================
# 1. PRICE RANGE DEPENDENCY
# ==================================================

def get_price_range(
    min_price: float | None = Query(default=None,
        gt=0,
        description="Minimum product price"
    ),

    max_price: float | None = Query(default=None,
        gt=0,
        description="Maximum product price"
    )
)->dict[str, float | None]:
    """
    Validate minimum and maximum product prices.

    Returns:
        Dictionary containing validated price filters.
    """

    # Check whether minimum price exceeds maximum price
    if (
        min_price is not None
        and max_price is not None
        and min_price > max_price
    ):

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Minimum price cannot exceed maximum price"
        )

    # Return validated price filters
    return {
        "min_price": min_price,
        "max_price": max_price
    }


# ==================================================
# 2. PRODUCT FILTER DEPENDENCY
# ==================================================

def product_filter(
    price_filters: dict = Depends(get_price_range),

    keyword: str | None = Query(
        default=None,
        min_length=1,
        description="Search products by name"
    )
)-> dict[str, str | float | None]:
    """
    Combine keyword and price filters.

    Nested dependency:
        product_filter()
            |
            +---- get_price_range()

    Returns:
        Dictionary containing all product filters.
    """

    # Combine keyword and price filters
    filters = {
        "keyword": keyword,
        "min_price": price_filters["min_price"],
        "max_price": price_filters["max_price"]
    }

    return filters

# ==================================================
# 3. YIELD DEPENDENCY
# ==================================================

def get_product_resource():
    """
    Demonstrate resource management using yield.

    Lifecycle:
        1. Acquire resource.
        2. Provide resource to endpoint.
        3. Execute endpoint logic.
        4. Clean up resource after request.

    Note:
        This is a learning example.
        In production, this pattern is commonly used
        for database sessions and other resources.
    """

    # Step 1: Acquire resource
    resource = {
        "service": "Product Management Service",
        "status": "active"
    }

    print("Resource acquired")

    try:

        # Step 2: Provide resource to endpoint
        yield resource

    finally:

        # Step 3: Clean up resource
        print("Resource cleanup completed")