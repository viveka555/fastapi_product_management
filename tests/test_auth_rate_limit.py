
import fakeredis
import pytest

from fastapi.testclient import TestClient
from redis.exceptions import ConnectionError as RedisConnectionError

from app.main import app
from app.dependencies.database import get_db
from app.dependencies.rate_limit import get_redis


@pytest.fixture
def fake_redis_client():
    return fakeredis.FakeRedis(decode_responses=True)


@pytest.fixture
def rate_limited_client(fake_redis_client, db_session):

    app.dependency_overrides[get_db] = lambda: db_session
    app.dependency_overrides[get_redis] = lambda: fake_redis_client

    try:
        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)
        app.dependency_overrides.pop(get_redis, None)

def test_login_allows_first_five_attempts(rate_limited_client):
    for _ in range(5):
        response = rate_limited_client.post(
            "/auth/login",
            json={
                "email": "unknown@test.com",
                "password": "WrongPassword123!",
            },
        )

        assert response.status_code == 401


def test_login_blocks_sixth_attempt(rate_limited_client):
    for _ in range(5):
        rate_limited_client.post(
            "/auth/login",
            json={
                "email": "unknown@test.com",
                "password": "WrongPassword123!",
            },
        )

    response = rate_limited_client.post(
        "/auth/login",
        json={
            "email": "unknown@test.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 429

    assert response.json()["detail"] == (
        "Too many login attempts. Please try again later."
    )

    assert "Retry-After" in response.headers


def test_login_rate_limit_resets_after_counter_expiry(
    rate_limited_client,
    fake_redis_client,
):
    for _ in range(5):
        rate_limited_client.post(
            "/auth/login",
            json={
                "email": "unknown@test.com",
                "password": "WrongPassword123!",
            },
        )

    # Simulate expiry of the rate-limit window.
    fake_redis_client.delete("rate_limit:login:testclient")

    response = rate_limited_client.post(
        "/auth/login",
        json={
            "email": "unknown@test.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_login_returns_503_when_redis_is_unavailable(db_session):

    class BrokenRedis:
        def incr(self, key):
            raise RedisConnectionError("Redis unavailable")

    app.dependency_overrides[get_db] = lambda: db_session
    app.dependency_overrides[get_redis] = lambda: BrokenRedis()

    try:
        with TestClient(app) as test_client:
            response = test_client.post(
                "/auth/login",
                json={
                    "email": "unknown@test.com",
                    "password": "WrongPassword123!",
                },
            )

        assert response.status_code == 503

    finally:
        app.dependency_overrides.pop(get_db, None)
        app.dependency_overrides.pop(get_redis, None)