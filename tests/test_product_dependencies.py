"""
Tests for product dependencies.
"""

from app.dependencies.product import get_product_resource


def test_get_product_resource() -> None:
    # Step 1: Create the generator
    resource_generator = get_product_resource()

    # Step 2: Execute until the yield statement
    resource = next(resource_generator)

    # Step 3: Verify the resource
    assert resource == {
        "service": "Product Management Service",
        "status": "active"
    }

    # Step 4: Close the generator
    # This triggers the finally block.
    resource_generator.close()
    