
import jwt
import pytest

from datetime import datetime, timedelta, timezone

from app.config import JWT_SECRET_KEY, JWT_ALGORITHM
from app.security.jwt import create_access_token, create_refresh_token


@pytest.mark.parametrize(
    "path",
    [
        "/products/",
        "/products/resource-test",
        "/products/999999",
    ],
)
def test_product_routes_reject_missing_token(client, path):
    response = client.get(path)

    assert response.status_code in (401, 403)


def test_product_route_rejects_malformed_token(client):
    response = client.get(
        "/products/",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_product_route_rejects_wrong_signature(client, admin_user):
    now = datetime.now(timezone.utc)

    invalid_token = jwt.encode(
        {
            "sub": str(admin_user.user_id),
            "type": "access",
            "iat": now,
            "exp": now + timedelta(minutes=15),
        },
        "incorrect-secret-key",
        algorithm=JWT_ALGORITHM,
    )

    response = client.get(
        "/products/",
        headers={"Authorization": f"Bearer {invalid_token}"},
    )

    assert response.status_code == 401


def test_product_route_rejects_expired_token(client, admin_user):
    now = datetime.now(timezone.utc)

    expired_token = jwt.encode(
        {
            "sub": str(admin_user.user_id),
            "type": "access",
            "iat": now - timedelta(minutes=30),
            "exp": now - timedelta(minutes=15),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    response = client.get(
        "/products/",
        headers={"Authorization": f"Bearer {expired_token}"},
    )

    assert response.status_code == 401


def test_product_route_rejects_refresh_token(client, admin_user):
    refresh_token, _, _ = create_refresh_token(admin_user.user_id)

    response = client.get(
        "/products/",
        headers={"Authorization": f"Bearer {refresh_token}"},
    )

    assert response.status_code == 401


def test_product_route_rejects_nonexistent_user(client):
    token = create_access_token(99999999)

    response = client.get(
        "/products/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_product_route_rejects_inactive_user(client, normal_user):
    normal_user.is_active = False

    response = client.get(
        "/products/",
        headers={
            "Authorization": f"Bearer {create_access_token(normal_user.user_id)}"
        },
    )

    assert response.status_code == 401


def test_product_route_rejects_invalid_subject(client):
    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": "not-a-user-id",
            "type": "access",
            "iat": now,
            "exp": now + timedelta(minutes=15),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    response = client.get(
        "/products/",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401