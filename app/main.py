"""
Main Application Module

This is the entry point of the Product Management API.

Responsibilities:
    1. Initialize the FastAPI application.
    2. Configure API metadata.
    3. Register application routers.
    4. Define the root endpoint.
"""

# --------------------------------------------------
# 1. Import Required Modules
# --------------------------------------------------

from fastapi import FastAPI

# Import the product router.
# This router contains all product-related API endpoints.
from app.routers.product import router as product_router

from app.routers.auth import router as auth_router


# --------------------------------------------------
# 2. Initialize FastAPI Application
# --------------------------------------------------

app = FastAPI(
    title="Product Management API",
    description=(
        "A REST API for managing products. "
        "Supports product creation, retrieval, updating, "
        "deletion, filtering, and pagination."
    ),
    version="1.0.0"
)


# --------------------------------------------------
# 3. Register Application Routers
# --------------------------------------------------

# Register the product router with the main FastAPI application.
#
# The product router already has:
#     prefix="/products"
#     tags=["Products"]
#
# Therefore, all product endpoints become available
# through the main application.
#
# Examples:
#     POST   /products/
#     GET    /products/
#     GET    /products/{product_id}
#     PUT    /products/{product_id}
#     PATCH  /products/{product_id}
#     DELETE /products/{product_id}

app.include_router(product_router)
app.include_router(auth_router)


# --------------------------------------------------
# 4. Root Endpoint
# --------------------------------------------------

@app.get(
    "/",
    tags=["Home"],
    summary="Welcome endpoint"
)
def home():
    """
    Root endpoint of the Product Management API.

    Purpose:
        Confirms that the API application is running.

    Returns:
        A welcome message in JSON format.
    """

    return {
        "message": "Welcome to Product Management API",
        "status": "running",
        "version": "1.0.0"
    }