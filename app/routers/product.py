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

from fastapi import APIRouter, Depends, HTTPException, Query, status

# Import Pydantic schemas
from app.schemas.product import CreateProduct, ProductOut, ProductUpdate

# Import temporary in-memory storage
from app.database.storage import products

# Import reusable filtering dependency
from app.dependencies.product import product_filter

# Import reusable yeild dependency 
from app.dependencies.product import get_product_resource

# Import the Product ORM model representing the PostgreSQL products table.
from app.models.product import Product

# Import IntegrityError to handle database constraint violations.
from sqlalchemy.exc import IntegrityError

# Import select to construct SQL SELECT queries using SQLAlchemy 2.x.
# Example: select(Product) retrieves product records from the database.
from sqlalchemy import select

# Import Session to represent an active SQLAlchemy database session.
# We use this session to query, insert, update, and delete records.
from sqlalchemy.orm import Session

# Import get_db, our database dependency.
# It creates a database session and closes it after the request finishes.
from app.dependencies.database import get_db

from app.dependencies.auth import get_current_user, require_role

# --------------------------------------------------
# 1. Create API Router
# --------------------------------------------------

router = APIRouter(
    prefix="/products",
    tags=["Products"],
    dependencies=[Depends(get_current_user)]
)


# ==================================================
# 2. CREATE PRODUCT
# ==================================================

@router.post(
    "/",
    dependencies=[Depends(require_role("admin"))],
    response_model=ProductOut,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    product: CreateProduct,
    db: Session = Depends(get_db)
) -> Product:
    """
    Create a new product in PostgreSQL.

    Logic:
        1. Receive product details from request body.
        2. Check whether product ID already exists.
        3. If it exists, return HTTP 409.
        4. Create a SQLAlchemy ORM object.
        5. Add the object to the database session.
        6. Commit the transaction.
        7. Refresh the object.
        8. Return the created product.
    """

    # Step 1: Check whether the product ID already exists.
    # db.get() searches using the primary key.
    existing_product = db.get(Product, product.product_id)

    if existing_product is not None:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product already exists"
        )

    # Step 2: Create a SQLAlchemy ORM object.
    # Convert the incoming Pydantic data into a Product model.
    new_product = Product(
        product_id=product.product_id,
        name=product.name,
        price=product.price,
        quantity=product.quantity
    )

    try:

        # Step 3: Add the new product to the database session.
        db.add(new_product)

        # Step 4: Commit the transaction.
        # PostgreSQL executes the INSERT operation.
        db.commit()

        # Step 5: Refresh the object with database values.
        db.refresh(new_product)

    except IntegrityError:

        # Step 6: Roll back the transaction if a database
        # constraint violation occurs.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product could not be created because of a database constraint violation"
        )

    # Step 7: Return the created SQLAlchemy object.
    # FastAPI converts it into the ProductOut response.
    return new_product

# ==================================================
# 3. GET ALL PRODUCTS WITH FILTERING AND PAGINATION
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
    Retrieve products from PostgreSQL.

    Supports:
        1. Keyword filtering.
        2. Minimum price filtering.
        3. Maximum price filtering.
        4. Pagination.
    """

    # Step 1: Create a SQL SELECT statement.
    # This statement will retrieve records from the products table.
    statement = select(Product)

    # Step 2: Extract filter values from the dependency.
    keyword = filters["keyword"]
    min_price = filters["min_price"]
    max_price = filters["max_price"]

    # Step 3: Apply keyword filtering.
    # ilike() performs case-insensitive matching in PostgreSQL.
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

    # Step 6: Apply pagination.
    # offset() skips records.
    # limit() restricts the number of returned records.
    statement = (
        statement
        .order_by(Product.product_id.asc())
        .offset(skip)
        .limit(limit)
    )

    # Step 7: Execute the SQL query.
    # scalars() extracts Product ORM objects from the result.
    # all() returns all matching records as a list.
    products = db.scalars(statement).all()

    # Step 8: Return products.
    # FastAPI converts ORM objects into ProductOut responses.
    return products

# ==================================================
# 4. YIELD DEPENDENCY TEST ENDPOINT
# ==================================================

@router.get("/resource-test")
def resource_test(
    resource: dict = Depends(get_product_resource)
):
    """
    Test the yield dependency.

    FastAPI receives the resource from get_product_resource().
    Cleanup runs after the request's dependency lifecycle.
    """

    return {
        "message": "Resource successfully received",
        "resource": resource
    }

# ==================================================
# 5. GET PRODUCT BY ID
# ==================================================

@router.get(
    "/{product_id}",
    response_model=ProductOut
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
) -> ProductOut:
    """
    Retrieve a single product from PostgreSQL using its ID.

    Logic:
        1. Receive product_id from the URL.
        2. Search for the product in PostgreSQL.
        3. If the product does not exist, return HTTP 404.
        4. Otherwise, return the product.
    """

    # Step 1: Retrieve the product using its primary key.
    # db.get() searches the database using the Product primary key.
    product = db.get(Product, product_id)

    # Step 2: Check whether the product exists.
    if product is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # Step 3: Return the SQLAlchemy ORM object.
    # FastAPI converts it into the ProductOut response schema.
    return product


# ==================================================
# 6. UPDATE PRODUCT USING PUT
# ==================================================

@router.put(
    "/{product_id}",
    dependencies=[Depends(require_role("admin"))],
    response_model=ProductOut
)
def update_product(
    product_id: int,
    product: CreateProduct,
    db: Session = Depends(get_db)
) -> Product:
    """
    Completely update an existing product in PostgreSQL.

    Logic:
        1. Retrieve the existing product using its ID.
        2. Return HTTP 404 if the product does not exist.
        3. Verify URL ID and request body ID match.
        4. Update all product attributes.
        5. Commit the transaction.
        6. Refresh the ORM object.
        7. Return the updated product.
    """

    # Step 1: Retrieve the existing product from PostgreSQL.
    existing_product = db.get(Product, product_id)

    # Step 2: Check whether the product exists.
    if existing_product is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # Step 3: Ensure URL ID and request body ID are identical.
    if product_id != product.product_id:

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product ID in URL and request body must match"
        )

    # Step 4: Update the existing ORM object's attributes.
    existing_product.name = product.name
    existing_product.price = product.price
    existing_product.quantity = product.quantity

    try:

        # Step 5: Commit changes to PostgreSQL.
        db.commit()

        # Step 6: Refresh the object with database values.
        db.refresh(existing_product)

    except IntegrityError:

        # Roll back the transaction if a database
        # integrity constraint is violated.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product update failed due to a database constraint violation"
        )

    # Step 7: Return the updated product.
    return existing_product


# ==================================================
# 7. DELETE PRODUCT
# ==================================================

@router.delete(
    "/{product_id}",
    dependencies=[Depends(require_role("admin"))],
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db)
) -> None:
    """
    Delete an existing product from PostgreSQL.

    Logic:
        1. Retrieve the product using its ID.
        2. Return HTTP 404 if the product does not exist.
        3. Mark the product for deletion.
        4. Commit the transaction.
        5. Return HTTP 204 with no response body.
    """

    # Step 1: Retrieve the existing product from PostgreSQL.
    existing_product = db.get(Product, product_id)

    # Step 2: Check whether the product exists.
    if existing_product is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    try:

        # Step 3: Mark the product for deletion.
        db.delete(existing_product)

        # Step 4: Commit the deletion to PostgreSQL.
        db.commit()

    except IntegrityError:

        # Step 5: Roll back if a database integrity
        # constraint prevents deletion.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product cannot be deleted because it is referenced by another record"
        )

    # Step 6: HTTP 204 means successful deletion.
    # No response body is returned.
    return None

# ==================================================
# 8. PARTIAL UPDATE USING PATCH
# ==================================================

@router.patch(
    "/{product_id}",
    dependencies=[Depends(require_role("admin"))],
    response_model=ProductOut
)
def partial_update_product(
    product_id: int,
    product: ProductUpdate,
    db: Session = Depends(get_db)
) -> Product:
    """
    Partially update an existing product in PostgreSQL.

    Logic:
        1. Retrieve the existing product using its ID.
        2. Return HTTP 404 if the product does not exist.
        3. Extract only explicitly supplied fields.
        4. Reject explicitly supplied null values.
        5. Update the supplied ORM attributes.
        6. Commit the transaction.
        7. Refresh the ORM object.
        8. Return the updated product.
    """

    # Step 1: Retrieve the existing product from PostgreSQL.
    existing_product = db.get(Product, product_id)

    # Step 2: Check whether the product exists.
    if existing_product is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # Step 3: Extract only fields provided by the client.
    # Fields omitted from the request will not be included.
    update_data = product.model_dump(exclude_unset=True)

    # Step 4: Reject explicitly supplied null values.
    # Our database columns do not allow NULL values.
    if any(value is None for value in update_data.values()):

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Product fields cannot be null"
        )

    # Step 5: Update only the supplied attributes.
    for field, value in update_data.items():

        setattr(existing_product, field, value)

    try:

        # Step 6: Commit changes to PostgreSQL.
        db.commit()

        # Step 7: Refresh the ORM object.
        db.refresh(existing_product)

    except IntegrityError:

        # Roll back the transaction if a database
        # constraint violation occurs.
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product update failed due to a database constraint violation"
        )

    # Step 8: Return the updated product.
    return existing_product