
import pytest

from app.security.jwt import (
    create_access_token,
    create_refresh_token,
    decode_token,
)


USER_ID = 101


def test_access_token_creation_and_decoding():
    token = create_access_token(USER_ID)

    assert isinstance(token, str)
    assert token

    payload = decode_token(token, "access")

    assert payload["sub"] == str(USER_ID)
    assert payload["type"] == "access"


def test_refresh_token_creation_and_decoding():
    token, jti, expires_at = create_refresh_token(USER_ID)

    assert isinstance(token, str)
    assert token
    assert jti
    assert expires_at is not None

    payload = decode_token(token, "refresh")

    assert payload["sub"] == str(USER_ID)
    assert payload["type"] == "refresh"
    assert payload["jti"] == jti


def test_refresh_token_cannot_be_used_as_access_token():
    token, _, _ = create_refresh_token(USER_ID)

    with pytest.raises(ValueError, match="Incorrect token type"):
        decode_token(token, "access")


def test_access_token_cannot_be_used_as_refresh_token():
    token = create_access_token(USER_ID)

    with pytest.raises(ValueError, match="Incorrect token type"):
        decode_token(token, "refresh")