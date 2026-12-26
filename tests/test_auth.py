
import jwt
import pytest

from datetime import datetime, timedelta, timezone

from app.config import JWT_SECRET_KEY, JWT_ALGORITHM
from app.models.refresh_token import RefreshToken


def test_register_user_success(client, db_session):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "New Test User",
            "email": "newuser@test.com",
            "password": "StrongPass123!",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["email"] == "newuser@test.com"
    assert data["full_name"] == "New Test User"
    assert data["role"] == "user"
    assert data["is_active"] is True
    assert "password" not in data
    assert "hashed_password" not in data


def test_register_duplicate_email(client, admin_user):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Duplicate User",
            "email": admin_user.email,
            "password": "StrongPass123!",
        },
    )

    assert response.status_code == 409


def test_register_invalid_email(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Invalid Email",
            "email": "not-an-email",
            "password": "StrongPass123!",
        },
    )

    assert response.status_code == 422


def test_register_short_password(client):
    response = client.post(
        "/auth/register",
        json={
            "full_name": "Short Password",
            "email": "shortpass@test.com",
            "password": "123",
        },
    )

    assert response.status_code == 422


def test_login_success(client, admin_user):
    response = client.post(
        "/auth/login",
        json={
            "email": admin_user.email,
            "password": "AdminTest123!",
        },
    )

    assert response.status_code == 200

    data = response.json()
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client, admin_user):
    response = client.post(
        "/auth/login",
        json={
            "email": admin_user.email,
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_login_unknown_email(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "unknown@test.com",
            "password": "StrongPass123!",
        },
    )

    assert response.status_code == 401


def test_login_inactive_user(client, normal_user):
    normal_user.is_active = False

    response = client.post(
        "/auth/login",
        json={
            "email": normal_user.email,
            "password": "UserTest123!",
        },
    )

    assert response.status_code == 401


def test_refresh_token_success(client, admin_user, db_session):
    login_response = client.post(
        "/auth/login",
        json={
            "email": admin_user.email,
            "password": "AdminTest123!",
        },
    )

    old_refresh_token = login_response.json()["refresh_token"]

    response = client.post(
        "/auth/refresh",
        json={"refresh_token": old_refresh_token},
    )

    assert response.status_code == 200

    data = response.json()
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["refresh_token"] != old_refresh_token


def test_old_refresh_token_cannot_be_reused(client, admin_user):
    login_response = client.post(
        "/auth/login",
        json={
            "email": admin_user.email,
            "password": "AdminTest123!",
        },
    )

    old_refresh_token = login_response.json()["refresh_token"]

    first_refresh = client.post(
        "/auth/refresh",
        json={"refresh_token": old_refresh_token},
    )
    assert first_refresh.status_code == 200

    second_refresh = client.post(
        "/auth/refresh",
        json={"refresh_token": old_refresh_token},
    )

    assert second_refresh.status_code == 401


def test_refresh_with_malformed_token(client):
    response = client.post(
        "/auth/refresh",
        json={"refresh_token": "this-is-not-a-valid-jwt"},
    )

    assert response.status_code == 401


def test_refresh_with_access_token(client, admin_user):
    login_response = client.post(
        "/auth/login",
        json={
            "email": admin_user.email,
            "password": "AdminTest123!",
        },
    )

    access_token = login_response.json()["access_token"]

    response = client.post(
        "/auth/refresh",
        json={"refresh_token": access_token},
    )

    assert response.status_code == 401


def test_refresh_with_expired_token(client, admin_user):
    now = datetime.now(timezone.utc)

    expired_token = jwt.encode(
        {
            "sub": str(admin_user.user_id),
            "type": "refresh",
            "jti": "expired-refresh-token",
            "iat": now - timedelta(days=2),
            "exp": now - timedelta(days=1),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    response = client.post(
        "/auth/refresh",
        json={"refresh_token": expired_token},
    )

    assert response.status_code == 401


def test_refresh_token_without_database_record(client, admin_user):
    now = datetime.now(timezone.utc)

    unregistered_token = jwt.encode(
        {
            "sub": str(admin_user.user_id),
            "type": "refresh",
            "jti": "not-stored-in-database",
            "iat": now,
            "exp": now + timedelta(days=1),
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM,
    )

    response = client.post(
        "/auth/refresh",
        json={"refresh_token": unregistered_token},
    )

    assert response.status_code == 401


def test_refresh_for_inactive_user(client, admin_user):
    login_response = client.post(
        "/auth/login",
        json={
            "email": admin_user.email,
            "password": "AdminTest123!",
        },
    )

    refresh_token = login_response.json()["refresh_token"]

    admin_user.is_active = False

    response = client.post(
        "/auth/refresh",
        json={"refresh_token": refresh_token},
    )

    assert response.status_code == 401



from app.models.refresh_token import RefreshToken


def test_logout_success(client, admin_user, db_session):
    # Login to obtain a refresh token.
    login_response = client.post(
        "/auth/login",
        json={
            "email": admin_user.email,
            "password": "AdminTest123!",
        },
    )

    assert login_response.status_code == 200
    refresh_token = login_response.json()["refresh_token"]

    # Logout using the refresh token.
    logout_response = client.post(
        "/auth/logout",
        json={"refresh_token": refresh_token},
    )

    assert logout_response.status_code == 204
    assert logout_response.content == b""

    # Verify that the database record is revoked.
    stored_token = db_session.query(RefreshToken).filter_by(
        user_id=admin_user.user_id
    ).first()

    assert stored_token is not None
    assert stored_token.revoked_at is not None


def test_logout_rejects_reuse_of_revoked_token(client, admin_user):
    login_response = client.post(
        "/auth/login",
        json={
            "email": admin_user.email,
            "password": "AdminTest123!",
        },
    )

    refresh_token = login_response.json()["refresh_token"]

    first_logout = client.post(
        "/auth/logout",
        json={"refresh_token": refresh_token},
    )

    assert first_logout.status_code == 204

    second_logout = client.post(
        "/auth/logout",
        json={"refresh_token": refresh_token},
    )

    assert second_logout.status_code == 401


def test_logout_rejects_access_token(client, admin_user):
    login_response = client.post(
        "/auth/login",
        json={
            "email": admin_user.email,
            "password": "AdminTest123!",
        },
    )

    access_token = login_response.json()["access_token"]

    response = client.post(
        "/auth/logout",
        json={"refresh_token": access_token},
    )

    assert response.status_code == 401


def test_logout_rejects_malformed_token(client):
    response = client.post(
        "/auth/logout",
        json={"refresh_token": "invalid-token"},
    )

    assert response.status_code == 401