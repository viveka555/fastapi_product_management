
"""
Authentication Router

Handles user registration and authentication APIs.
"""
import jwt

from app.dependencies.rate_limit import login_rate_limit

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.models.user import User
from app.schemas.auth import UserRegister, UserResponse
from app.security.password import hash_password

from app.schemas.auth import UserLogin, TokenResponse
from app.security.password import verify_password
from app.security.jwt import create_access_token, create_refresh_token

from app.models.refresh_token import RefreshToken

from datetime import datetime, timezone

from app.schemas.auth import RefreshRequest
from app.security.jwt import decode_token


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_user(
    user_data: UserRegister,
    db: Session = Depends(get_db),
):
    """
    Register a new application user.

    Workflow:
        1. Check whether email already exists.
        2. Hash the user's password.
        3. Create a User ORM object.
        4. Save the user in PostgreSQL.
        5. Return safe user information.
    """

    # Step 1: Check whether email already exists.
    existing_user = db.scalar(
        select(User).where(User.email == user_data.email)
    )

    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered.",
        )

    # Step 2: Hash the password.
    hashed_password = hash_password(user_data.password)

    # Step 3: Create User ORM object.
    new_user = User(
        full_name=user_data.full_name,
        email=user_data.email,
        hashed_password=hashed_password,
    )

    try:
        # Step 4: Save user to PostgreSQL.
        db.add(new_user)
        db.commit()
        db.refresh(new_user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered.",
        )

    # Step 5: Return safe user information.
    return new_user


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies =[Depends(login_rate_limit)],
    status_code=status.HTTP_200_OK,
)
def login_user(
    user_data: UserLogin,
    db: Session = Depends(get_db),
):
    """
    Authenticate a user and generate JWT tokens.

    Workflow:
        1. Find user by email.
        2. Verify submitted password using Argon2.
        3. Check whether account is active.
        4. Generate access token.
        5. Generate refresh token.
        6. Return both tokens.
    """

    # Step 1: Find user by email.
    user = db.scalar(
        select(User).where(User.email == user_data.email)
    )

    # Step 2: Verify user credentials.
    if user is None or not verify_password(
        user_data.password,
        user.hashed_password if user else "",
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Step 3: Check whether account is active.
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Step 4: Generate access token.
    access_token = create_access_token(
    user_id=user.user_id
)

    refresh_token, jti, expires_at = create_refresh_token(
        user_id=user.user_id
    )

    refresh_record = RefreshToken(
        jti=jti,
        user_id=user.user_id,
        expires_at=expires_at,
    )

    try:
        db.add(refresh_record)
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not create refresh token.",
        )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
)
def refresh_access_token(
    token_data: RefreshRequest,
    db: Session = Depends(get_db),
):
    # 1. Validate refresh JWT
    try:
        payload = decode_token(
            token=token_data.refresh_token,
            expected_type="refresh",
        )

        user_id = int(payload["sub"])
        jti = payload["jti"]

    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token.",
        )

    # 2. Lock the existing token record
    old_token = db.scalar(
        select(RefreshToken)
        .where(RefreshToken.jti == jti)
        .with_for_update()
    )

    now = datetime.now(timezone.utc)

    if (
        old_token is None
        or old_token.user_id != user_id
        or old_token.revoked_at is not None
        or old_token.expires_at <= now
    ):
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token is invalid or revoked.",
        )

    # 3. Check user status
    user = db.get(User, user_id)

    if user is None or not user.is_active:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User is inactive or unavailable.",
        )

    try:
        # 4. Revoke old refresh token
        old_token.revoked_at = now

        # 5. Generate new token pair
        access_token = create_access_token(user_id=user_id)

        new_refresh_token, new_jti, new_expires_at = (
            create_refresh_token(user_id=user_id)
        )

        # 6. Store new refresh token
        new_record = RefreshToken(
            jti=new_jti,
            user_id=user_id,
            expires_at=new_expires_at,
        )

        db.add(new_record)

        # Old-token revocation and new-token insertion
        # are committed together.
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not refresh authentication tokens.",
        )

    # 7. Return new token pair
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
    )



@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
)
def logout(
    request: RefreshRequest,
    db: Session = Depends(get_db),
) -> None:
    """
    Revoke the refresh token for the current session.

    Steps:
        1. Decode and validate the refresh JWT.
        2. Extract user_id and jti.
        3. Find the corresponding token in the database.
        4. Verify ownership, revocation status, and expiry.
        5. Mark the token as revoked.
        6. Commit the transaction.
    """

    # Step 1: Validate the refresh JWT.
    try:
        payload = decode_token(
            token=request.refresh_token,
            expected_type="refresh",
        )

        user_id = int(payload["sub"])
        jti = payload["jti"]

    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token.",
        )

    # Step 2: Find the refresh token in the database.
    stored_token = db.scalar(
        select(RefreshToken).where(RefreshToken.jti == jti)
    )

    now = datetime.now(timezone.utc)

    # Step 3: Validate the stored token.
    if (
        stored_token is None
        or stored_token.user_id != user_id
        or stored_token.revoked_at is not None
        or stored_token.expires_at <= now
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token is invalid or revoked.",
        )

    # Step 4: Revoke the session.
    try:
        stored_token.revoked_at = now
        db.commit()

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not revoke refresh token.",
        )

    # HTTP 204: successful logout, no response body.
    return None