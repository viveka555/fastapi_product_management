
from fastapi import Depends, HTTPException, Request, status
from redis import Redis
from redis.exceptions import RedisError

from app.config import REDIS_URL


# Create a Redis client.
# The connection is established when Redis is first accessed.
redis_client = Redis.from_url(
    REDIS_URL,
    decode_responses=True,
)


def get_redis() -> Redis:
    """
    Provide the shared Redis client.
    FastAPI tests can override this dependency.
    """
    return redis_client


def login_rate_limit(
    request: Request,
    redis: Redis = Depends(get_redis),
):
    """
    Allow a maximum of five login attempts per IP
    within a 60-second fixed window.
    """

    max_attempts = 5
    window_seconds = 60

    # Identify the client IP.
    # Use the direct connection address, not an untrusted
    # X-Forwarded-For header.
    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    redis_key = f"rate_limit:login:{client_ip}"

    try:
        # Increment the request counter.
        attempts = redis.incr(redis_key)

        # Start the window only on the first attempt.
        if attempts == 1:
            redis.expire(redis_key, window_seconds)

        # Check remaining time in the current window.
        ttl = redis.ttl(redis_key)

        # Defensive recovery if the key has no expiry.
        if ttl == -1:
            redis.expire(redis_key, window_seconds)
            ttl = window_seconds

        if attempts > max_attempts:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many login attempts. Please try again later.",
                headers={
                    "Retry-After": str(max(ttl, 1))
                },
            )

    except RedisError:
        # Fail closed: don't allow unlimited login attempts
        # when the rate-limit service is unavailable.
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication service is temporarily unavailable.",
            headers={"Retry-After": "5"},
        )