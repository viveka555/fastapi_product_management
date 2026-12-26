
"""
User ORM Model

Defines the structure of the users table
in the PostgreSQL database.
"""

from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class User(Base):
    """
    SQLAlchemy ORM model representing an application user.
    """

    __tablename__ = "users"

    # Primary key.
    user_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    # User's full name.
    full_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    # Email must be unique across all users.
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    # Store the password hash, never the original password.
    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # User role for future RBAC implementation.
    role: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="user",
        server_default="user",
    )

    # Account activation status.
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    # Account creation timestamp.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )