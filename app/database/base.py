"""
Database Base Module

Defines the common declarative base for SQLAlchemy ORM models.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class inherited by SQLAlchemy ORM models."""

    pass