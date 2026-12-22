"""
Basic application tests.

These tests verify that the FastAPI application
loads correctly and exposes its API documentation.
"""

from fastapi.testclient import TestClient

from app.main import app


# --------------------------------------------------
# 1. Create TestClient
# --------------------------------------------------

client = TestClient(app)


# --------------------------------------------------
# 2. Test OpenAPI documentation endpoint
# --------------------------------------------------

def test_openapi_schema_is_available() -> None:
    """
    Verify that the OpenAPI schema is accessible.
    """

    # Send GET request to OpenAPI endpoint.
    response = client.get("/openapi.json")

    # Verify HTTP response status.
    assert response.status_code == 200

    # Convert response into Python dictionary.
    response_data = response.json()

    # Verify product routes are registered.
    assert "/products/" in response_data["paths"]