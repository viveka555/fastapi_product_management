
"""
Product Router

Responsibilities:
    1. Create a product.
    2. Retrieve all products.
    3. Retrieve a product by ID.
    4. Update a product using PUT.
    5. Delete a product.
    6. Partially update a product using PATCH.

Storage:
    PostgreSQL using SQLAlchemy ORM.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.schemas.product import (
    CreateProduct,
    ProductOut,
    ProductUpdate,
)

from app.models.product import Product

from app.dependencies.database import get_db

from app.dependencies.product import (
    product_filter,
    get_product_resource,
)


# ==================================================
# 1. CREATE API ROUTER
# ==================================================

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


# ==================================================
# 2. CREATE PRODUCT - POST
# ==================================================

@router.post(
    "/",
    response_model=ProductOut,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    product: CreateProduct,
    db: Session = Depends(get_db)
) -> Product:

    """
    Create a new product in PostgreSQL.
    """

    # Check whether product already exists.
    existing_product = db.get(
        Product,
        product.product_id
    )

    if existing_product is not None:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product already exists"
        )

    # Create SQLAlchemy ORM object.
    new_product = Product(
        product_id=product.product_id,
        name=product.name,
        price=product.price,
        quantity=product.quantity
    )

    try:

        # Add object to SQLAlchemy session.
        db.add(new_product)

        # Permanently save the transaction.
        db.commit()

        # Retrieve database-generated values.
        db.refresh(new_product)

    except IntegrityError:

        # Roll back the failed transaction.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Product could not be created because of a "
                "database constraint violation"
            )
        )

    return new_product


# ==================================================
# 3. GET ALL PRODUCTS - GET
# ==================================================

@router.get(
    "/",
    response_model=list[ProductOut]
)
def get_all_products(
    filters: dict = Depends(product_filter),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):

    """
    Retrieve products with filtering and pagination.
    """

    # Construct SQL SELECT statement.
    statement = select(Product)

    keyword = filters["keyword"]
    min_price = filters["min_price"]
    max_price = filters["max_price"]

    # Keyword filtering.
    if keyword is not None:

        statement = statement.where(
            Product.name.ilike(f"%{keyword}%")
        )

    # Minimum price filtering.
    if min_price is not None:

        statement = statement.where(
            Product.price >= min_price
        )

    # Maximum price filtering.
    if max_price is not None:

        statement = statement.where(
            Product.price <= max_price
        )

    # Sorting and pagination.
    statement = (
        statement
        .order_by(Product.product_id.asc())
        .offset(skip)
        .limit(limit)
    )

    # Execute query against PostgreSQL.
    products = db.scalars(statement).all()

    return products


# ==================================================
# 4. YIELD DEPENDENCY TEST
# ==================================================

@router.get("/resource-test")
def resource_test(
    resource: dict = Depends(get_product_resource)
):

    """
    Test the existing yield dependency.
    """

    return {
        "message": "Resource successfully received",
        "resource": resource
    }


# ==================================================
# 5. GET PRODUCT BY ID - GET
# ==================================================

@router.get(
    "/{product_id}",
    response_model=ProductOut
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
) -> Product:

    """
    Retrieve a product using its primary key.
    """

    product = db.get(Product, product_id)

    if product is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    return product


# ==================================================
# 6. UPDATE PRODUCT - PUT
# ==================================================

@router.put(
    "/{product_id}",
    response_model=ProductOut
)
def update_product(
    product_id: int,
    product: CreateProduct,
    db: Session = Depends(get_db)
) -> Product:

    """
    Completely update an existing product.
    """

    existing_product = db.get(
        Product,
        product_id
    )

    if existing_product is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # Validate URL ID and request body ID.
    if product_id != product.product_id:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product ID in URL and request body must match"
        )

    # Update ORM attributes.
    existing_product.name = product.name
    existing_product.price = product.price
    existing_product.quantity = product.quantity

    try:

        db.commit()

        db.refresh(existing_product)

    except IntegrityError:

        # Roll back the failed transaction.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Product update failed due to a "
                "database constraint violation"
            )
        )

    return existing_product


# ==================================================
# 7. DELETE PRODUCT - DELETE
# ==================================================

@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
) -> None:

    """
    Delete a product permanently from PostgreSQL.
    """

    existing_product = db.get(
        Product,
        product_id
    )

    if existing_product is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    try:

        db.delete(existing_product)

        db.commit()

    except IntegrityError:

        # Roll back the failed transaction.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Product cannot be deleted because "
                "it is referenced by another record"
            )
        )

    return None


# ==================================================
# 8. PARTIAL UPDATE PRODUCT - PATCH
# ==================================================

@router.patch(
    "/{product_id}",
    response_model=ProductOut
)
def partial_update_product(
    product_id: int,
    product: ProductUpdate,
    db: Session = Depends(get_db)
) -> Product:

    """
    Partially update an existing product.
    """

    existing_product = db.get(
        Product,
        product_id
    )

    if existing_product is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # Extract only fields explicitly provided.
    update_data = product.model_dump(
        exclude_unset=True
    )

    # Reject explicitly supplied null values.
    if any(
        value is None
        for value in update_data.values()
    ):

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Product fields cannot be null"
        )

    # Update only supplied attributes.
    for field, value in update_data.items():

        setattr(
            existing_product,
            field,
            value
        )

    try:

        db.commit()

        db.refresh(existing_product)

    except IntegrityError:

        # Roll back the failed transaction.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Product update failed due to a "
                "database constraint violation"
            )
        )

    return existing_product
