
"""
Create products table with PostgreSQL sequence.

Revision ID: e0848a3cd292
Revises:
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# --------------------------------------------------
# 1. Revision Identifiers
# --------------------------------------------------

revision: str = "e0848a3cd292"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# --------------------------------------------------
# 2. Upgrade Migration
# --------------------------------------------------

def upgrade() -> None:
    """Create the products table and its ID sequence."""

    # Create the sequence used to generate product IDs.
    op.execute(
        "CREATE SEQUENCE products_product_id_seq"
    )

    # Create the products table.
    op.create_table(
        "products",

        sa.Column(
            "product_id",
            sa.Integer(),
            server_default=sa.text(
                "nextval('products_product_id_seq'::regclass)"
            ),
            nullable=False,
        ),

        sa.Column(
            "name",
            sa.String(length=150),
            nullable=False,
        ),

        sa.Column(
            "price",
            sa.Numeric(precision=10, scale=2),
            nullable=False,
        ),

        sa.Column(
            "quantity",
            sa.Integer(),
            nullable=False,
        ),

        sa.PrimaryKeyConstraint(
            "product_id",
            name="products_pkey",
        ),

        sa.CheckConstraint(
            "price > 0",
            name="check_product_price_positive",
        ),

        sa.CheckConstraint(
            "quantity >= 0",
            name="check_product_quantity_non_negative",
        ),
    )

    # Associate the sequence with the product_id column.
    op.execute(
        """
        ALTER SEQUENCE products_product_id_seq
        OWNED BY products.product_id
        """
    )


# --------------------------------------------------
# 3. Downgrade Migration
# --------------------------------------------------

def downgrade() -> None:
    """Remove the products table and its owned sequence."""

    # Dropping the table automatically drops its owned sequence.
    op.drop_table("products")
    