"""
Tests for product API endpoints.
"""

from app.main import app

from tests.conftest import TestClient

from unittest.mock import MagicMock

from sqlalchemy.exc import IntegrityError

from app.dependencies.database import get_db

import importlib.util

from pathlib import Path

import pytest


def test_get_all_products(client: TestClient) -> None:
    """
    Verify that GET /products/ returns HTTP 200.
    """

    response = client.get("/products/")

    assert response.status_code == 200

    # Response must be a JSON list.
    assert isinstance(response.json(), list)

# --------------------------------------------------------------
# Testing Filtering Logic
# ----------------------------------------------------------------

def test_get_products_by_keyword(client: TestClient) -> None:
    """
    Verify keyword filtering in GET /products/.
    """

    # Send GET request with keyword parameter.
    response = client.get(
        "/products/",
        params={"keyword": "laptop"}
    )

    # Verify successful response.
    assert response.status_code == 200

    # Extract response data.
    products = response.json()

    # Verify every returned product contains the keyword.
    for product in products:
        assert "laptop" in product["name"].lower()

# ---------------------------------------------------------
# Testing Price Filters
# ---------------------------------------------------------
def test_get_products_by_min_price(client: TestClient) -> None:
    """
    Verify that returned products meet the minimum price.
    """

    min_price = 1000

    response = client.get(
        "/products/",
        params={"min_price": min_price}
    )

    assert response.status_code == 200

    products = response.json()

    for product in products:
        assert product["price"] >= min_price

def test_get_products_by_max_price(client: TestClient) -> None:
    """
    Verify that returned products do not exceed maximum price.
    """

    max_price = 2000

    response = client.get(
        "/products/",
        params={"max_price": max_price}
    )

    assert response.status_code == 200

    products = response.json()

    for product in products:
        assert product["price"] <= max_price

# -----------------------------------------------------------
#Combined Filters and Pagination
# -----------------------------------------------------------

def test_get_products_with_combined_filters(client: TestClient) -> None:
    """
    Verify that keyword and price filters work together.
    """

    response = client.get(
        "/products/",
        params={
            "keyword": "laptop",
            "min_price": 1000,
            "max_price": 80000
        }
    )

    assert response.status_code == 200

    products = response.json()

    for product in products:
        assert "laptop" in product["name"].lower()
        assert product["price"] >= 1000
        assert product["price"] <= 80000

def test_get_products_pagination(client: TestClient) -> None:
    """
    Verify that pagination respects the requested limit.
    """

    response = client.get(
        "/products/",
        params={
            "skip": 0,
            "limit": 5
        }
    )

    assert response.status_code == 200

    products = response.json()

    assert len(products) <= 5

# -----------------------------------------------------------
# Testing Invalid Inputs
# -----------------------------------------------------------
def test_invalid_price_range(client: TestClient) -> None:
    """
    Verify that minimum price cannot exceed maximum price.
    """

    response = client.get(
        "/products/",
        params={
            "min_price": 5000,
            "max_price": 1000
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Minimum price cannot exceed maximum price"
    )

def test_negative_skip_validation(client: TestClient) -> None:
    """
    Verify that negative skip values are rejected.
    """

    response = client.get(
        "/products/",
        params={"skip": -5}
    )

    assert response.status_code == 422

def test_invalid_limit_validation(client: TestClient) -> None:
    """
    Verify that limit cannot exceed 100.
    """

    response = client.get(
        "/products/",
        params={"limit": 150}
    )

    assert response.status_code == 422

# -----------------------------------------------------------
# First POST Test
# ----------------------------------------------------------
def test_create_product(client: TestClient) -> None:
    """
    Verify that a new product can be created.
    """

    payload = {
        "product_id": 900001,
        "name": "Test Laptop",
        "price": 55000,
        "quantity": 10
    }

    response = client.post(
        "/products/",
        json=payload
    )

    # Verify successful creation.
    assert response.status_code == 201

    # Extract response data.
    product = response.json()

    # Verify returned product information.
    assert product["product_id"] == 900001
    assert product["name"] == "Test Laptop"
    assert product["price"] == 55000
    assert product["quantity"] == 10

# -----------------------------------------------------------
# Test Duplicate Product ID
# ----------------------------------------------------------
def test_create_duplicate_product(client: TestClient) -> None:
    """
    Verify that duplicate product IDs are rejected.
    """

    payload = {
        "product_id": 900002,
        "name": "Gaming Laptop",
        "price": 75000,
        "quantity": 5
    }

    # First request: create product.
    first_response = client.post(
        "/products/",
        json=payload
    )

    assert first_response.status_code == 201

    # Second request: use the same product ID.
    second_response = client.post(
        "/products/",
        json=payload
    )

    # Duplicate product should be rejected.
    assert second_response.status_code == 409

def test_create_product_with_invalid_price(
    client: TestClient
) -> None:
    """
    Verify that products with invalid prices are rejected.
    """

    payload = {
        "product_id": 900003,
        "name": "Invalid Laptop",
        "price": -500,
        "quantity": 5
    }

    response = client.post(
        "/products/",
        json=payload
    )

    assert response.status_code == 422

# -----------------------------------------------------------
# Test successful PUT request
#-----------------------------------------------------------
def test_update_product(client: TestClient) -> None:
    """
    Verify that an existing product can be fully updated.
    """

    # Step 1: Create a product.
    create_payload = {
        "product_id": 900004,
        "name": "Old Laptop",
        "price": 45000,
        "quantity": 5
    }

    create_response = client.post(
        "/products/",
        json=create_payload
    )

    assert create_response.status_code == 201

    # Step 2: Prepare updated product information.
    update_payload = {
        "product_id": 900004,
        "name": "Updated Laptop",
        "price": 60000,
        "quantity": 10
    }

    # Step 3: Send PUT request.
    response = client.put(
        "/products/900004",
        json=update_payload
    )

    # Step 4: Verify successful update.
    assert response.status_code == 200

    updated_product = response.json()

    # Step 5: Verify updated fields.
    assert updated_product["name"] == "Updated Laptop"
    assert updated_product["price"] == 60000
    assert updated_product["quantity"] == 10

# -----------------------------------------------------------
#Test PUT with nonexistent product ID
# -----------------------------------------------------------
def test_update_nonexistent_product(
    client: TestClient
) -> None:
    """
    Verify that updating a nonexistent product returns 404.
    """

    payload = {
        "product_id": 999999,
        "name": "Unknown Product",
        "price": 10000,
        "quantity": 5
    }

    response = client.put(
        "/products/999999",
        json=payload
    )

    assert response.status_code == 404

# -----------------------------------------------------------
# Test successful partial update
# -----------------------------------------------------------
def test_patch_product(client: TestClient) -> None:
    # Step 1: Create a product
    payload = {
        "product_id": 900005,
        "name": "Old Laptop",
        "price": 45000,
        "quantity": 5
    }

    create_response = client.post("/products/", json=payload)

    assert create_response.status_code == 201

    # Step 2: Update only the product price
    update_payload = {
        "price": 50000
    }

    response = client.patch(
        "/products/900005",
        json=update_payload
    )

    # Step 3: Verify response
    assert response.status_code == 200

    product = response.json()

    assert product["product_id"] == 900005
    assert product["name"] == "Old Laptop"
    assert product["price"] == 50000
    assert product["quantity"] == 5

# -----------------------------------------------------------
# Test PATCH for a nonexistent product
# -----------------------------------------------------------
def test_patch_nonexistent_product(client: TestClient) -> None:
    response = client.patch(
        "/products/999999",
        json={"price": 50000}
    )

    assert response.status_code == 404

# ------------------------------------------------------------
#Test successful product deletion
# ------------------------------------------------------------
def test_delete_product(client: TestClient) -> None:
    # Step 1: Create a product
    payload = {
        "product_id": 900006,
        "name": "Delete Laptop",
        "price": 45000,
        "quantity": 5
    }

    create_response = client.post(
        "/products/",
        json=payload
    )

    assert create_response.status_code == 201

    # Step 2: Delete the product
    response = client.delete("/products/900006")

    assert response.status_code == 204

    # Step 3: Verify that the product no longer exists
    get_response = client.get("/products/900006")

    assert get_response.status_code == 404

# ------------------------------------------------------------
#Test deleting a nonexistent product
# ------------------------------------------------------------
def test_delete_nonexistent_product(client: TestClient) -> None:
    response = client.delete("/products/999999")

    assert response.status_code == 404

#Test GET Product by ID

def test_get_product_by_id(client: TestClient) -> None:
    # Step 1: Create a product
    payload = {
        "product_id": 900007,
        "name": "Gaming Laptop",
        "price": 75000,
        "quantity": 8
    }

    create_response = client.post(
        "/products/",
        json=payload
    )

    assert create_response.status_code == 201

    # Step 2: Retrieve the product using its ID
    response = client.get("/products/900007")

    # Step 3: Verify response
    assert response.status_code == 200

    product = response.json()

    assert product["product_id"] == 900007
    assert product["name"] == "Gaming Laptop"
    assert product["price"] == 75000
    assert product["quantity"] == 8

#Test PUT ID mismatch
def test_update_product_id_mismatch(
    client: TestClient
) -> None:

    # Step 1: Create a product
    payload = {
        "product_id": 900008,
        "name": "Office Laptop",
        "price": 45000,
        "quantity": 5
    }

    create_response = client.post(
        "/products/",
        json=payload
    )

    assert create_response.status_code == 201

    # Step 2: Send a different ID in the request body
    update_payload = {
        "product_id": 900009,
        "name": "Updated Laptop",
        "price": 50000,
        "quantity": 10
    }

    response = client.put(
        "/products/900008",
        json=update_payload
    )

    # Step 3: Verify validation error
    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Product ID in URL and request body must match"
    )

#Testing PATCH with explicit null
def test_patch_product_with_null_value(
    client: TestClient
) -> None:

    # Step 1: Create a product
    payload = {
        "product_id": 900010,
        "name": "Test Laptop",
        "price": 50000,
        "quantity": 5
    }

    create_response = client.post(
        "/products/",
        json=payload
    )

    assert create_response.status_code == 201

    # Step 2: Send an explicit null value
    update_payload = {
        "name": None
    }

    response = client.patch(
        "/products/900010",
        json=update_payload
    )

    # Step 3: Verify validation response
    assert response.status_code == 422

    assert response.json()["detail"] == (
        "Product fields cannot be null"
    )

#Test the resource endpoint
def test_resource_test_endpoint(client: TestClient) -> None:
    """
    Test the resource endpoint.

    Verify that the endpoint successfully receives
    the resource provided by the yield dependency.
    """

    response = client.get("/products/resource-test")

    # Verify HTTP response.
    assert response.status_code == 200

    # Extract response JSON.
    data = response.json()

    # Verify response message.
    assert data["message"] == "Resource successfully received"

    # Verify resource data.
    assert data["resource"] == {
        "service": "Product Management Service",
        "status": "active"
    }

#POST IntegrityError
def test_create_product_integrity_error(
    client: TestClient,
) -> None:
    """
    Test POST endpoint when database commit raises IntegrityError.
    """

    # Step 1: Create a mock database session.
    mock_db = MagicMock()

    # Step 2: Simulate product ID does not already exist.
    mock_db.get.return_value = None

    # Step 3: Simulate database commit failure.
    mock_db.commit.side_effect = IntegrityError(
        "INSERT INTO products",
        {},
        Exception("Simulated database constraint violation"),
    )

    # Step 4: Override the database dependency.
    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        # Step 5: Send POST request.
        payload = {
            "product_id": 900011,
            "name": "Test Laptop",
            "price": 50000,
            "quantity": 5,
        }

        response = client.post("/products/", json=payload)

        # Step 6: Verify HTTP 409 response.
        assert response.status_code == 409

        assert response.json()["detail"] == (
            "Product could not be created because of a "
            "database constraint violation"
        )

        # Step 7: Verify rollback was called.
        mock_db.rollback.assert_called_once()

    finally:
        # Restore the original database dependency.
        app.dependency_overrides.pop(get_db, None)

#Add POST exception test

def test_create_product_integrity_error(
    client: TestClient,
) -> None:
    """
    Test POST endpoint when database commit raises IntegrityError.
    """

    # Step 1: Create a fake database session.
    mock_db = MagicMock()

    # Step 2: Simulate that the product does not exist.
    mock_db.get.return_value = None

    # Step 3: Force commit() to raise IntegrityError.
    mock_db.commit.side_effect = IntegrityError(
        "INSERT INTO products",
        {},
        Exception("Simulated database constraint violation"),
    )

    # Step 4: Save the existing database dependency override.
    previous_override = app.dependency_overrides.get(get_db)

    # Step 5: Define a temporary dependency override.
    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        # Step 6: Send POST request.
        payload = {
            "product_id": 900011,
            "name": "Test Laptop",
            "price": 50000,
            "quantity": 5,
        }

        response = client.post("/products/", json=payload)

        # Step 7: Verify HTTP response.
        assert response.status_code == 409

        assert response.json()["detail"] == (
            "Product could not be created because of a "
            "database constraint violation"
        )

        # Step 8: Verify rollback was executed.
        mock_db.rollback.assert_called_once()

    finally:
        # Step 9: Restore the original dependency override.
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override


def test_update_product_integrity_error(
    client: TestClient,
) -> None:
    """
    Test PUT endpoint when database commit raises IntegrityError.
    """

    # Step 1: Create a mock database session.
    mock_db = MagicMock()

    # Step 2: Simulate an existing product.
    existing_product = MagicMock()

    existing_product.product_id = 900012
    existing_product.name = "Old Laptop"
    existing_product.price = 40000
    existing_product.quantity = 3

    mock_db.get.return_value = existing_product

    # Step 3: Simulate database commit failure.
    mock_db.commit.side_effect = IntegrityError(
        "UPDATE products",
        {},
        Exception("Simulated database constraint violation"),
    )

    # Step 4: Save the existing dependency override.
    previous_override = app.dependency_overrides.get(get_db)

    # Step 5: Create temporary database override.
    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        # Step 6: Prepare updated product data.
        payload = {
            "product_id": 900012,
            "name": "Updated Laptop",
            "price": 55000,
            "quantity": 5,
        }

        # Step 7: Send PUT request.
        response = client.put(
            "/products/900012",
            json=payload,
        )

        # Step 8: Verify HTTP 409 response.
        assert response.status_code == 409

        assert response.json()["detail"] == (
            "Product update failed due to a "
            "database constraint violation"
        )

        # Step 9: Verify rollback was executed.
        mock_db.rollback.assert_called_once()

    finally:
        # Step 10: Restore the previous dependency override.
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override

#Test DELETE IntegrityError

def test_delete_product_integrity_error(
    client: TestClient,
) -> None:
    """
    Test DELETE endpoint when database commit raises IntegrityError.
    """

    # Step 1: Create mock database session.
    mock_db = MagicMock()

    # Step 2: Simulate an existing product.
    existing_product = MagicMock()
    existing_product.product_id = 900013

    mock_db.get.return_value = existing_product

    # Step 3: Simulate database constraint violation.
    mock_db.commit.side_effect = IntegrityError(
        "DELETE FROM products",
        {},
        Exception("Simulated foreign key constraint violation"),
    )

    # Step 4: Save existing dependency override.
    previous_override = app.dependency_overrides.get(get_db)

    # Step 5: Override database dependency.
    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        # Step 6: Send DELETE request.
        response = client.delete("/products/900013")

        # Step 7: Verify HTTP 409.
        assert response.status_code == 409

        assert response.json()["detail"] == (
            "Product cannot be deleted because "
            "it is referenced by another record"
        )

        # Step 8: Verify database operations.
        mock_db.delete.assert_called_once_with(existing_product)
        mock_db.rollback.assert_called_once()

    finally:
        # Step 9: Restore previous dependency override.
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override

#PATCH IntegrityError testing
def test_patch_product_integrity_error(
    client: TestClient,
) -> None:
    """
    Test PATCH endpoint when database commit raises IntegrityError.
    """

    # Step 1: Create mock database.
    mock_db = MagicMock()

    # Step 2: Simulate an existing product.
    existing_product = MagicMock()
    existing_product.product_id = 900014
    existing_product.name = "Old Laptop"
    existing_product.price = 40000
    existing_product.quantity = 3

    mock_db.get.return_value = existing_product

    # Step 3: Simulate database commit failure.
    mock_db.commit.side_effect = IntegrityError(
        "UPDATE products",
        {},
        Exception("Simulated database constraint violation"),
    )

    # Step 4: Preserve the existing dependency override.
    previous_override = app.dependency_overrides.get(get_db)

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        # Step 5: Send PATCH request.
        response = client.patch(
            "/products/900014",
            json={"price": 60000},
        )

        # Step 6: Validate API response.
        assert response.status_code == 409

        assert response.json()["detail"] == (
            "Product update failed due to a "
            "database constraint violation"
        )

        # Step 7: Verify rollback.
        mock_db.rollback.assert_called_once()

    finally:
        # Step 8: Restore previous dependency override.
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override

#root endpoint
def test_root_endpoint(client: TestClient) -> None:
    """
    Verify that the root endpoint returns the welcome message.
    """

    response = client.get("/")

    assert response.status_code == 200

    assert response.json() == {
        "message": "Welcome to Product Management API",
        "status": "running",
        "version": "1.0.0",
    }

#configuration failure


def test_database_configuration_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Verify that missing database configuration raises RuntimeError.
    """

    # Prevent .env from loading values during this test.
    monkeypatch.setattr(
        "dotenv.load_dotenv",
        lambda: None,
    )

    # Remove required environment variables.
    required_variables = [
        "DB_HOST",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
    ]

    for variable in required_variables:
        monkeypatch.delenv(variable, raising=False)

    # Locate the database connection module.
    project_root = Path(__file__).resolve().parents[1]

    module_path = (
        project_root
        / "app"
        / "database"
        / "connection.py"
    )

    # Load the module independently to execute its configuration check.
    spec = importlib.util.spec_from_file_location(
        "connection_missing_config_test",
        module_path,
    )

    assert spec is not None
    assert spec.loader is not None

    module = importlib.util.module_from_spec(spec)

    # Verify the expected exception.
    with pytest.raises(
        RuntimeError,
        match="Database configuration is incomplete",
    ):
        spec.loader.exec_module(module)
