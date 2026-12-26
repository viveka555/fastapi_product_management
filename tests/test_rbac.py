
import pytest

from app.models.product import Product


@pytest.fixture
def existing_product(db_session):
    product = Product(
        product_id=9001,
        name="RBAC Test Product",
        price=1000.0,
        quantity=10,
    )
    db_session.add(product)
    db_session.flush()
    return product


def test_normal_user_can_read_all_products(client, user_headers):
    response = client.get("/products/", headers=user_headers)

    assert response.status_code == 200


def test_normal_user_can_read_product_resource(client, user_headers):
    response = client.get(
        "/products/resource-test",
        headers=user_headers,
    )

    assert response.status_code == 200


def test_normal_user_can_read_product_by_id(
    client,
    user_headers,
    existing_product,
):
    response = client.get(
        f"/products/{existing_product.product_id}",
        headers=user_headers,
    )

    assert response.status_code == 200


def test_normal_user_cannot_create_product(client, user_headers):
    response = client.post(
        "/products/",
        headers=user_headers,
        json={
            "product_id": 9002,
            "name": "Unauthorized Product",
            "price": 1000,
            "quantity": 5,
        },
    )

    assert response.status_code == 403


def test_normal_user_cannot_update_product(
    client,
    user_headers,
    existing_product,
):
    response = client.put(
        f"/products/{existing_product.product_id}",
        headers=user_headers,
        json={
            "product_id": existing_product.product_id,
            "name": "Unauthorized Update",
            "price": 2000,
            "quantity": 20,
        },
    )

    assert response.status_code == 403


def test_normal_user_cannot_patch_product(
    client,
    user_headers,
    existing_product,
):
    response = client.patch(
        f"/products/{existing_product.product_id}",
        headers=user_headers,
        json={"price": 2000},
    )

    assert response.status_code == 403


def test_normal_user_cannot_delete_product(
    client,
    user_headers,
    existing_product,
):
    response = client.delete(
        f"/products/{existing_product.product_id}",
        headers=user_headers,
    )

    assert response.status_code == 403


def test_admin_can_create_product(client, admin_headers):
    response = client.post(
        "/products/",
        headers=admin_headers,
        json={
            "product_id": 9101,
            "name": "Admin Created Product",
            "price": 1500,
            "quantity": 10,
        },
    )

    assert response.status_code == 201
    assert isinstance(response.json()["product_id"], int)
    assert response.json()["product_id"] != 9101


def test_admin_can_update_product(
    client,
    admin_headers,
    existing_product,
):
    response = client.put(
        f"/products/{existing_product.product_id}",
        headers=admin_headers,
        json={
            "product_id": existing_product.product_id,
            "name": "Admin Updated Product",
            "price": 2500,
            "quantity": 25,
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Admin Updated Product"


def test_admin_can_patch_product(
    client,
    admin_headers,
    existing_product,
):
    response = client.patch(
        f"/products/{existing_product.product_id}",
        headers=admin_headers,
        json={"price": 3000},
    )

    assert response.status_code == 200
    assert response.json()["price"] == 3000


def test_admin_can_delete_product(
    client,
    admin_headers,
    existing_product,
):
    response = client.delete(
        f"/products/{existing_product.product_id}",
        headers=admin_headers,
    )

    assert response.status_code == 204
    assert response.content == b""


def test_admin_cannot_update_product_with_mismatched_ids(
    client,
    admin_headers,
    existing_product,
):
    response = client.put(
        f"/products/{existing_product.product_id}",
        headers=admin_headers,
        json={
            "product_id": 9999,
            "name": "Mismatched Product",
            "price": 1000,
            "quantity": 5,
        },
    )

    assert response.status_code == 400