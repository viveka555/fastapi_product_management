"""
Product ORM Model Tests

Tests the Product model's metadata and column definitions.
"""

from sqlalchemy import Integer, Numeric, String

from app.models.product import Product


def test_product_table_name() -> None:
    """Verify the mapped database table name."""

    assert Product.__tablename__ == "products"


def test_product_primary_key() -> None:
    """Verify that product_id is the primary key."""

    assert Product.__table__.primary_key.columns.keys() == [
        "product_id"
    ]


def test_product_column_types() -> None:
    """Verify the SQLAlchemy column types."""

    assert isinstance(
        Product.__table__.c.product_id.type,
        Integer,
    )

    assert isinstance(
        Product.__table__.c.name.type,
        String,
    )

    assert isinstance(
        Product.__table__.c.price.type,
        Numeric,
    )


def test_product_columns_are_not_nullable() -> None:
    """Verify that required columns do not allow NULL."""

    for column in Product.__table__.columns:
        assert column.nullable is False