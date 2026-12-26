
"""
Tests for Product Management API.

This module tests:
    1. Root endpoint.
    2. Product CRUD operations.
    3. Product filtering and pagination.
    4. Request validation.
    5. OAuth authentication integration.
    6. Database integrity errors and rollback.
    7. Application and database configuration.

All database-backed tests use the isolated PostgreSQL test database
configured in tests/conftest.py.
"""

import importlib.util
from collections.abc import Generator
from decimal import Decimal
from pathlib import Path
from unittest.mock import MagicMock

import dotenv
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.main import app
from app.models.product import Product
from app.models.user import User


# ============================================================
# 1. AUTHENTICATION FIXTURES
# ============================================================

@pytest.fixture(autouse=True)
def authenticate_product_tests(request: pytest.FixtureRequest) -> None:
    """
    Authenticate product API tests as an admin by default.

    Existing product tests can focus on product functionality.
    Dedicated authorization tests can replace the client headers
    with normal-user or unauthenticated credentials.
    """
    if "client" not in request.fixturenames:
        return

    client = request.getfixturevalue("client")
    admin_headers = request.getfixturevalue("admin_headers")

    client.headers.update(admin_headers)


@pytest.fixture
def mock_db_auth(admin_user: User) -> Generator[None, None, None]:
    """
    Override the current-user dependency with an admin user.

    This fixture is useful when testing database failures with
    mocked database sessions.
    """
    previous_override = app.dependency_overrides.get(get_current_user)

    app.dependency_overrides[get_current_user] = lambda: admin_user

    try:
        yield
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_current_user, None)
        else:
            app.dependency_overrides[get_current_user] = previous_override


# ============================================================
# 2. TEST DATA FIXTURE
# ============================================================

@pytest.fixture()
def sample_products(db_session: Session) -> list[Product]:
    """
    Insert sample products into the test database.

    The db_session fixture rolls back these changes after
    each test, so test data does not persist.
    """
    products = [
        Product(
            name="Laptop Pro",
            price=Decimal("75000.00"),
            quantity=10,
        ),
        Product(
            name="Laptop Air",
            price=Decimal("55000.00"),
            quantity=5,
        ),
        Product(
            name="Wireless Mouse",
            price=Decimal("1500.00"),
            quantity=20,
        ),
        Product(
            name="Mechanical Keyboard",
            price=Decimal("2500.00"),
            quantity=15,
        ),
        Product(
            name="Desktop Monitor",
            price=Decimal("12000.00"),
            quantity=8,
        ),
    ]

    db_session.add_all(products)
    db_session.flush()

    return products


# ============================================================
# 3. ROOT ENDPOINT
# ============================================================

def test_root_endpoint(client: TestClient) -> None:
    """Verify that the root endpoint returns the welcome message."""
    response = client.get("/")

    assert response.status_code == 200

    assert response.json() == {
        "message": "Welcome to Product Management API",
        "status": "running",
        "version": "1.0.0",
    }


# ============================================================
# 4. GET ALL PRODUCTS
# ============================================================

def test_get_all_products(
    client: TestClient,
    sample_products: list[Product],
) -> None:
    """Verify that GET /products/ returns all inserted products."""
    response = client.get("/products/")

    assert response.status_code == 200

    products = response.json()

    assert isinstance(products, list)
    assert len(products) == len(sample_products)

    assert all("product_id" in product for product in products)


def test_get_product_by_id(
    client: TestClient,
    sample_products: list[Product],
) -> None:
    """Verify that a product can be retrieved using its ID."""
    expected_product = sample_products[0]

    response = client.get(
        f"/products/{expected_product.product_id}"
    )

    assert response.status_code == 200

    product = response.json()

    assert product["product_id"] == expected_product.product_id
    assert product["name"] == "Laptop Pro"
    assert Decimal(str(product["price"])) == Decimal("75000.00")
    assert product["quantity"] == 10


def test_get_nonexistent_product(client: TestClient) -> None:
    """Verify that retrieving an unknown product returns 404."""
    response = client.get("/products/999999")

    assert response.status_code == 404


# ============================================================
# 5. PRODUCT FILTERING
# ============================================================

def test_get_products_by_keyword(
    client: TestClient,
    sample_products: list[Product],
) -> None:
    """Verify keyword filtering."""
    response = client.get(
        "/products/",
        params={"keyword": "laptop"},
    )

    assert response.status_code == 200

    products = response.json()

    assert len(products) == 2

    for product in products:
        assert "laptop" in product["name"].lower()


def test_get_products_by_min_price(
    client: TestClient,
    sample_products: list[Product],
) -> None:
    """Verify minimum price filtering."""
    min_price = Decimal("10000.00")

    response = client.get(
        "/products/",
        params={"min_price": str(min_price)},
    )

    assert response.status_code == 200

    products = response.json()

    assert len(products) == 3

    for product in products:
        assert Decimal(str(product["price"])) >= min_price


def test_get_products_by_max_price(
    client: TestClient,
    sample_products: list[Product],
) -> None:
    """Verify maximum price filtering."""
    max_price = Decimal("2500.00")

    response = client.get(
        "/products/",
        params={"max_price": str(max_price)},
    )

    assert response.status_code == 200

    products = response.json()

    assert len(products) == 2

    for product in products:
        assert Decimal(str(product["price"])) <= max_price


def test_get_products_with_combined_filters(
    client: TestClient,
    sample_products: list[Product],
) -> None:
    """Verify keyword and price filters work together."""
    response = client.get(
        "/products/",
        params={
            "keyword": "laptop",
            "min_price": "50000",
            "max_price": "80000",
        },
    )

    assert response.status_code == 200

    products = response.json()

    assert len(products) == 2

    for product in products:
        assert "laptop" in product["name"].lower()

        price = Decimal(str(product["price"]))

        assert Decimal("50000") <= price <= Decimal("80000")


# ============================================================
# 6. PAGINATION
# ============================================================

def test_get_products_pagination(
    client: TestClient,
    sample_products: list[Product],
) -> None:
    """Verify that pagination respects the requested limit."""
    response = client.get(
        "/products/",
        params={
            "skip": 0,
            "limit": 2,
        },
    )

    assert response.status_code == 200

    products = response.json()

    assert len(products) == 2


def test_get_products_with_skip(
    client: TestClient,
    sample_products: list[Product],
) -> None:
    """Verify that skip excludes the requested number of records."""
    response = client.get(
        "/products/",
        params={
            "skip": 2,
            "limit": 2,
        },
    )

    assert response.status_code == 200

    products = response.json()

    assert len(products) == 2


def test_get_products_with_large_skip(
    client: TestClient,
    sample_products: list[Product],
) -> None:
    """Verify that an offset beyond available records returns an empty list."""
    response = client.get(
        "/products/",
        params={
            "skip": 100,
            "limit": 10,
        },
    )

    assert response.status_code == 200
    assert response.json() == []


# ============================================================
# 7. INVALID FILTER INPUTS
# ============================================================

def test_invalid_price_range(client: TestClient) -> None:
    """Verify minimum price cannot exceed maximum price."""
    response = client.get(
        "/products/",
        params={
            "min_price": 5000,
            "max_price": 1000,
        },
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Minimum price cannot exceed maximum price"
    )


def test_negative_skip_validation(client: TestClient) -> None:
    """Verify negative skip values are rejected."""
    response = client.get(
        "/products/",
        params={"skip": -5},
    )

    assert response.status_code == 422


def test_invalid_limit_validation(client: TestClient) -> None:
    """Verify limit cannot exceed 100."""
    response = client.get(
        "/products/",
        params={"limit": 150},
    )

    assert response.status_code == 422


def test_zero_min_price_validation(client: TestClient) -> None:
    """Verify that zero is rejected as a minimum price."""
    response = client.get(
        "/products/",
        params={"min_price": 0},
    )

    assert response.status_code == 422


# ============================================================
# 8. POST - CREATE PRODUCT
# ============================================================

def test_create_product(client: TestClient) -> None:
    """Verify that a product can be created successfully."""
    payload = {
        "name": "Test Laptop",
        "price": "55000.00",
        "quantity": 10,
    }

    response = client.post(
        "/products/",
        json=payload,
    )

    assert response.status_code == 201

    product = response.json()

    assert isinstance(product["product_id"], int)
    assert product["product_id"] > 0

    assert product["name"] == "Test Laptop"
    assert Decimal(str(product["price"])) == Decimal("55000.00")
    assert product["quantity"] == 10


def test_create_product_with_invalid_price(
    client: TestClient,
) -> None:
    """Verify that a negative product price is rejected."""
    payload = {
        "name": "Invalid Laptop",
        "price": "-500.00",
        "quantity": 5,
    }

    response = client.post(
        "/products/",
        json=payload,
    )

    assert response.status_code == 422


def test_create_product_with_zero_price(
    client: TestClient,
) -> None:
    """Verify that zero product price is rejected."""
    payload = {
        "name": "Zero Price Product",
        "price": "0.00",
        "quantity": 5,
    }

    response = client.post(
        "/products/",
        json=payload,
    )

    assert response.status_code == 422


def test_create_product_with_negative_quantity(
    client: TestClient,
) -> None:
    """Verify that negative product quantity is rejected."""
    payload = {
        "name": "Invalid Quantity Product",
        "price": "1000.00",
        "quantity": -5,
    }

    response = client.post(
        "/products/",
        json=payload,
    )

    assert response.status_code == 422


def test_create_product_without_name(
    client: TestClient,
) -> None:
    """Verify that product name is required."""
    payload = {
        "price": "1000.00",
        "quantity": 5,
    }

    response = client.post(
        "/products/",
        json=payload,
    )

    assert response.status_code == 422


def test_create_product_with_product_id(
    client: TestClient,
) -> None:
    """
    Verify that clients cannot supply their own product ID.

    This test assumes Pydantic's default extra-field behavior:
    unknown fields are ignored.
    """
    payload = {
        "product_id": 900001,
        "name": "Client ID Product",
        "price": "1000.00",
        "quantity": 5,
    }

    response = client.post(
        "/products/",
        json=payload,
    )

    assert response.status_code == 201

    product = response.json()

    assert product["product_id"] != 900001


# ============================================================
# 9. PUT - FULL PRODUCT UPDATE
# ============================================================

def test_update_product(client: TestClient) -> None:
    """Verify that an existing product can be fully updated."""
    create_payload = {
        "name": "Old Laptop",
        "price": "45000.00",
        "quantity": 5,
    }

    create_response = client.post(
        "/products/",
        json=create_payload,
    )

    assert create_response.status_code == 201

    product_id = create_response.json()["product_id"]

    update_payload = {
        "name": "Updated Laptop",
        "price": "60000.00",
        "quantity": 10,
    }

    response = client.put(
        f"/products/{product_id}",
        json=update_payload,
    )

    assert response.status_code == 200

    updated_product = response.json()

    assert updated_product["product_id"] == product_id
    assert updated_product["name"] == "Updated Laptop"
    assert Decimal(str(updated_product["price"])) == Decimal("60000.00")
    assert updated_product["quantity"] == 10


def test_update_nonexistent_product(
    client: TestClient,
) -> None:
    """Verify that updating a nonexistent product returns 404."""
    payload = {
        "name": "Unknown Product",
        "price": "10000.00",
        "quantity": 5,
    }

    response = client.put(
        "/products/999999",
        json=payload,
    )

    assert response.status_code == 404


def test_update_product_invalid_price(
    client: TestClient,
) -> None:
    """Verify PUT rejects invalid prices."""
    create_response = client.post(
        "/products/",
        json={
            "name": "Laptop",
            "price": "45000.00",
            "quantity": 5,
        },
    )

    assert create_response.status_code == 201

    product_id = create_response.json()["product_id"]

    response = client.put(
        f"/products/{product_id}",
        json={
            "name": "Updated Laptop",
            "price": "-100",
            "quantity": 5,
        },
    )

    assert response.status_code == 422


# ============================================================
# 10. PATCH - PARTIAL PRODUCT UPDATE
# ============================================================

def test_patch_product(client: TestClient) -> None:
    """Verify that only the specified product field is updated."""
    create_response = client.post(
        "/products/",
        json={
            "name": "Old Laptop",
            "price": "45000.00",
            "quantity": 5,
        },
    )

    assert create_response.status_code == 201

    product_id = create_response.json()["product_id"]

    response = client.patch(
        f"/products/{product_id}",
        json={"price": "50000.00"},
    )

    assert response.status_code == 200

    product = response.json()

    assert product["product_id"] == product_id
    assert product["name"] == "Old Laptop"
    assert Decimal(str(product["price"])) == Decimal("50000.00")
    assert product["quantity"] == 5


def test_patch_nonexistent_product(
    client: TestClient,
) -> None:
    """Verify PATCH returns 404 for a nonexistent product."""
    response = client.patch(
        "/products/999999",
        json={"price": "50000.00"},
    )

    assert response.status_code == 404


def test_patch_product_with_null_value(
    client: TestClient,
) -> None:
    """Verify PATCH rejects explicitly supplied null values."""
    create_response = client.post(
        "/products/",
        json={
            "name": "Test Laptop",
            "price": "50000.00",
            "quantity": 5,
        },
    )

    assert create_response.status_code == 201

    product_id = create_response.json()["product_id"]

    response = client.patch(
        f"/products/{product_id}",
        json={"name": None},
    )

    assert response.status_code == 422

    assert response.json()["detail"] == (
        "Product fields cannot be null"
    )


def test_patch_product_with_negative_quantity(
    client: TestClient,
) -> None:
    """Verify PATCH rejects negative quantities."""
    create_response = client.post(
        "/products/",
        json={
            "name": "Test Laptop",
            "price": "50000.00",
            "quantity": 5,
        },
    )

    assert create_response.status_code == 201

    product_id = create_response.json()["product_id"]

    response = client.patch(
        f"/products/{product_id}",
        json={"quantity": -10},
    )

    assert response.status_code == 422


# ============================================================
# 11. DELETE - PRODUCT DELETION
# ============================================================

def test_delete_product(client: TestClient) -> None:
    """Verify that a product can be deleted."""
    create_response = client.post(
        "/products/",
        json={
            "name": "Delete Laptop",
            "price": "45000.00",
            "quantity": 5,
        },
    )

    assert create_response.status_code == 201

    product_id = create_response.json()["product_id"]

    response = client.delete(
        f"/products/{product_id}"
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/products/{product_id}"
    )

    assert get_response.status_code == 404


def test_delete_nonexistent_product(
    client: TestClient,
) -> None:
    """Verify deleting an unknown product returns 404."""
    response = client.delete("/products/999999")

    assert response.status_code == 404


# ============================================================
# 12. YIELD DEPENDENCY RESOURCE TEST
# ============================================================

def test_resource_test_endpoint(client: TestClient) -> None:
    """Verify the resource endpoint receives the yielded resource."""
    response = client.get("/products/resource-test")

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Resource successfully received"

    assert data["resource"] == {
        "service": "Product Management Service",
        "status": "active",
    }


# ============================================================
# 13. DATABASE ERROR SIMULATION
# ============================================================

def create_integrity_error(statement: str) -> IntegrityError:
    """
    Create a simulated SQLAlchemy IntegrityError.

    This helper tests database error handling without
    intentionally violating real database constraints.
    """
    return IntegrityError(
        statement,
        {},
        Exception("Simulated database constraint violation"),
    )


def test_create_product_integrity_error(
    client: TestClient,
    mock_db_auth: None,
) -> None:
    """Verify POST handles database integrity errors."""
    mock_db = MagicMock()

    mock_db.commit.side_effect = create_integrity_error(
        "INSERT INTO products"
    )

    previous_override = app.dependency_overrides.get(get_db)

    def override_get_db() -> Generator[MagicMock, None, None]:
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.post(
            "/products/",
            json={
                "name": "Test Laptop",
                "price": "50000.00",
                "quantity": 5,
            },
        )

        assert response.status_code == 409

        assert response.json()["detail"] == (
            "Product could not be created because of a "
            "database constraint violation."
        )

        mock_db.rollback.assert_called_once()

    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override


def test_update_product_integrity_error(
    client: TestClient,
    mock_db_auth: None,
) -> None:
    """Verify PUT handles database integrity errors."""
    mock_db = MagicMock()

    existing_product = MagicMock()

    existing_product.product_id = 900012
    existing_product.name = "Old Laptop"
    existing_product.price = Decimal("40000.00")
    existing_product.quantity = 3

    mock_db.get.return_value = existing_product

    mock_db.commit.side_effect = create_integrity_error(
        "UPDATE products"
    )

    previous_override = app.dependency_overrides.get(get_db)

    def override_get_db() -> Generator[MagicMock, None, None]:
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.put(
            "/products/900012",
            json={
                "name": "Updated Laptop",
                "price": "55000.00",
                "quantity": 5,
            },
        )

        assert response.status_code == 409

        assert response.json()["detail"] == (
            "Product update failed because of a "
            "database constraint violation."
        )

        mock_db.rollback.assert_called_once()

    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override


def test_patch_product_integrity_error(
    client: TestClient,
    mock_db_auth: None,
) -> None:
    """Verify PATCH handles database integrity errors."""
    mock_db = MagicMock()

    existing_product = MagicMock()

    existing_product.product_id = 900014
    existing_product.name = "Old Laptop"
    existing_product.price = Decimal("40000.00")
    existing_product.quantity = 3

    mock_db.get.return_value = existing_product

    mock_db.commit.side_effect = create_integrity_error(
        "UPDATE products"
    )

    previous_override = app.dependency_overrides.get(get_db)

    def override_get_db() -> Generator[MagicMock, None, None]:
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.patch(
            "/products/900014",
            json={"price": "60000.00"},
        )

        assert response.status_code == 409

        assert response.json()["detail"] == (
            "Product update failed because of a "
            "database constraint violation."
        )

        mock_db.rollback.assert_called_once()

    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override


def test_delete_product_integrity_error(
    client: TestClient,
    mock_db_auth: None,
) -> None:
    """Verify DELETE handles database integrity errors."""
    mock_db = MagicMock()

    existing_product = MagicMock()
    existing_product.product_id = 900013

    mock_db.get.return_value = existing_product

    mock_db.commit.side_effect = create_integrity_error(
        "DELETE FROM products"
    )

    previous_override = app.dependency_overrides.get(get_db)

    def override_get_db() -> Generator[MagicMock, None, None]:
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.delete("/products/900013")

        assert response.status_code == 409

        assert response.json()["detail"] == (
            "Product cannot be deleted because "
            "it is referenced by another record."
        )

        mock_db.delete.assert_called_once_with(existing_product)

        mock_db.rollback.assert_called_once()

    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override


# ============================================================
# 14. DATABASE CONFIGURATION VALIDATION
# ============================================================

def test_database_configuration_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Verify missing database configuration raises RuntimeError.

    The connection module is loaded independently so its
    configuration validation executes again.
    """
    # Prevent the .env file from restoring removed variables.
    monkeypatch.setattr(
        dotenv,
        "load_dotenv",
        lambda *args, **kwargs: None,
    )

    required_variables = [
        "APP_ENV",
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_TEST_NAME",
        "DB_USER",
        "DB_PASSWORD",
    ]

    for variable in required_variables:
        monkeypatch.delenv(variable, raising=False)

    project_root = Path(__file__).resolve().parents[1]

    module_path = (
        project_root
        / "app"
        / "database"
        / "connection.py"
    )

    spec = importlib.util.spec_from_file_location(
        "connection_missing_config_test",
        module_path,
    )

    assert spec is not None
    assert spec.loader is not None

    module = importlib.util.module_from_spec(spec)

    with pytest.raises(
        RuntimeError,
        match="Database configuration is incomplete",
    ):
        spec.loader.exec_module(module)
