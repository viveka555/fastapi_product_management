"""
Database Dependency Unit Tests

Tests the get_db dependency lifecycle.
"""

from unittest.mock import MagicMock, patch

from app.dependencies.database import get_db


@patch("app.dependencies.database.SessionLocal")
def test_get_db_creates_session(
    mock_session_local: MagicMock,
) -> None:
    """Verify that get_db creates a database session."""

    mock_db = MagicMock()
    mock_session_local.return_value = mock_db

    db_generator = get_db()

    db = next(db_generator)

    assert db is mock_db
    mock_session_local.assert_called_once()


@patch("app.dependencies.database.SessionLocal")
def test_get_db_closes_session(
    mock_session_local: MagicMock,
) -> None:
    """Verify that get_db closes the session after use."""

    mock_db = MagicMock()
    mock_session_local.return_value = mock_db

    db_generator = get_db()

    next(db_generator)

    try:
        next(db_generator)
    except StopIteration:
        pass

    mock_db.close.assert_called_once()