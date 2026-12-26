
"""
Product Router

This module contains all API endpoints related to product management.

Available operations:
    1. Create a product       - POST
    2. Get all products       - GET
    3. Get product by ID      - GET
    4. Update product         - PUT
    5. Delete product         - DELETE
    6. Partially update       - PATCH
"""

# --------------------------------------------------
# 1. Import Required Modules
# --------------------------------------------------

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.dependencies.product import (
    get_product_resource,
    product_filter,
)
from app.models.product import Product
from app.schemas.product import (
    CreateProduct,
    ProductOut,
    ProductUpdate,
)


from app.dependencies.auth import get_current_user, require_role

# --------------------------------------------------
# 2. Create API Router
# --------------------------------------------------

router = APIRouter(
    prefix="/products",
    tags=["Products"],
    dependencies=[Depends(get_current_user)],
)

# ==================================================
# 3. CREATE PRODUCT
# ==================================================

@router.post(
    "/",
    dependencies=[Depends(require_role("admin"))],
    response_model=ProductOut,
    status_code=status.HTTP_201_CREATED,
)
def create_product(
    product: CreateProduct,
    db: Session = Depends(get_db),
) -> Product:
    """
    Create a new product in PostgreSQL.

    Logic:
        1. Receive product details.
        2. Create a SQLAlchemy ORM object.
        3. Add the object to the database session.
        4. Commit the transaction.
        5. Refresh the object.
        6. Return the created product.
    """

    # Step 1: Convert Pydantic data into an ORM object.
    # PostgreSQL generates product_id automatically.
    create_data = product.model_dump()
    create_data.pop("product_id", None)
    new_product = Product(
        **create_data
    )

    try:
        # Step 2: Add the product to the session.
        db.add(new_product)

        # Step 3: Commit the transaction.
        db.commit()

        # Step 4: Refresh the object with database values.
        db.refresh(new_product)

    except IntegrityError as exc:

        # Roll back the failed transaction.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Product could not be created "
                "because of a database constraint violation."
            ),
        ) from exc

    # Step 5: Return the created product.
    return new_product


# ==================================================
# 4. GET ALL PRODUCTS
#    FILTERING AND PAGINATION
# ==================================================

@router.get(
    "/",
    response_model=list[ProductOut],
)
def get_all_products(
    filters: dict[str, Any] = Depends(product_filter),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[Product]:
    """
    Retrieve products from PostgreSQL.

    Supports:
        1. Keyword filtering.
        2. Minimum price filtering.
        3. Maximum price filtering.
        4. Pagination.
    """

    # Step 1: Create a SELECT statement.
    statement = select(Product)

    # Step 2: Extract filter values.
    keyword = filters["keyword"]
    min_price = filters["min_price"]
    max_price = filters["max_price"]

    # Step 3: Apply keyword filtering.
    if keyword is not None:
        statement = statement.where(
            Product.name.ilike(f"%{keyword}%")
        )

    # Step 4: Apply minimum price filtering.
    if min_price is not None:
        statement = statement.where(
            Product.price >= min_price
        )

    # Step 5: Apply maximum price filtering.
    if max_price is not None:
        statement = statement.where(
            Product.price <= max_price
        )

    # Step 6: Apply pagination and ordering.
    statement = (
        statement
        .order_by(Product.product_id.asc())
        .offset(skip)
        .limit(limit)
    )

    # Step 7: Execute the database query.
    products = db.scalars(statement).all()

    # Step 8: Return matching products.
    return list(products)


# ==================================================
# 5. YIELD DEPENDENCY TEST ENDPOINT
# ==================================================

@router.get("/resource-test")
def resource_test(
    resource: dict = Depends(get_product_resource),
) -> dict:
    """
    Test the yield dependency.

    FastAPI receives the resource from the dependency.
    Cleanup runs after the request dependency lifecycle.
    """

    return {
        "message": "Resource successfully received",
        "resource": resource,
    }


# ==================================================
# 6. GET PRODUCT BY ID
# ==================================================

@router.get(
    "/{product_id}",
    response_model=ProductOut,
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
) -> Product:
    """
    Retrieve a product using its primary key.
    """

    # Step 1: Retrieve product from PostgreSQL.
    product = db.get(Product, product_id)

    # Step 2: Check whether the product exists.
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    # Step 3: Return the ORM object.
    return product


# ==================================================
# 7. UPDATE PRODUCT USING PUT
# ==================================================

@router.put(
    "/{product_id}",
    dependencies=[Depends(require_role("admin"))],
    response_model=ProductOut,
)
def update_product(
    product_id: int,
    product: CreateProduct,
    db: Session = Depends(get_db),
) -> Product:
    """
    Completely update an existing product.

    All product fields must be supplied.
    """

    # Reject a body product ID that does not match the URL.
    if (
        product.product_id is not None
        and product.product_id != product_id
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product ID in the request body must match the URL",
        )

    # Step 1: Retrieve the existing product.
    existing_product = db.get(Product, product_id)

    # Step 2: Check whether the product exists.
    if existing_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    # Step 3: Extract all validated request fields.
    update_data = product.model_dump(
        exclude={"product_id"}
    )

    # Step 4: Update the ORM object.
    for field, value in update_data.items():
        setattr(existing_product, field, value)

    try:
        # Step 5: Commit changes to PostgreSQL.
        db.commit()

        # Step 6: Refresh the ORM object.
        db.refresh(existing_product)

    except IntegrityError as exc:

        # Roll back the failed transaction.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Product update failed because "
                "of a database constraint violation."
            ),
        ) from exc

    # Step 7: Return updated product.
    return existing_product


# ==================================================
# 8. DELETE PRODUCT
# ==================================================

@router.delete(
    "/{product_id}",
    dependencies=[Depends(require_role("admin"))],
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
) -> None:
    """
    Delete an existing product from PostgreSQL.
    """

    # Step 1: Retrieve the product.
    existing_product = db.get(Product, product_id)

    # Step 2: Check whether the product exists.
    if existing_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    try:
        # Step 3: Mark the product for deletion.
        db.delete(existing_product)

        # Step 4: Commit the deletion.
        db.commit()

    except IntegrityError as exc:

        # Roll back if a database constraint prevents deletion.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Product cannot be deleted because "
                "it is referenced by another record."
            ),
        ) from exc

    # HTTP 204 returns no response body.
    return None


# ==================================================
# 9. PARTIAL UPDATE USING PATCH
# ==================================================

@router.patch(
    "/{product_id}",
    dependencies=[Depends(require_role("admin"))],
    response_model=ProductOut,
)
def partial_update_product(
    product_id: int,
    product: ProductUpdate,
    db: Session = Depends(get_db),
) -> Product:
    """
    Partially update an existing product.

    Only fields supplied by the client are updated.
    """

    # Step 1: Retrieve the existing product.
    existing_product = db.get(Product, product_id)

    # Step 2: Check whether the product exists.
    if existing_product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    # Step 3: Extract explicitly supplied fields.
    update_data = product.model_dump(
        exclude_unset=True
    )

    # Step 4: Reject explicitly supplied null values.
    if any(value is None for value in update_data.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Product fields cannot be null",
        )

    # Step 5: Update only supplied attributes.
    for field, value in update_data.items():
        setattr(existing_product, field, value)

    try:
        # Step 6: Commit changes to PostgreSQL.
        db.commit()

        # Step 7: Refresh the ORM object.
        db.refresh(existing_product)

    except IntegrityError as exc:

        # Roll back the failed transaction.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Product update failed because "
                "of a database constraint violation."
            ),
        ) from exc

    # Step 8: Return the updated product.
    return existing_product

