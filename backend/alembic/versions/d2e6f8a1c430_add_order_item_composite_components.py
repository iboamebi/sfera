"""Persist composite instrument components on order items.

Revision ID: d2e6f8a1c430
Revises: c8d1f6a2b940
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "d2e6f8a1c430"
down_revision: str | Sequence[str] | None = "c8d1f6a2b940"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create the order-item component snapshot table."""
    op.create_unique_constraint(
        "uq_order_items_id_order_id",
        "order_items",
        ["id", "order_id"],
    )
    op.create_table(
        "order_item_components",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "archived",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
        sa.Column("order_item_id", sa.UUID(), nullable=False),
        sa.Column("order_id", sa.UUID(), nullable=False),
        sa.Column("instrument_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(
            ["order_item_id", "order_id"],
            ["order_items.id", "order_items.order_id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(["instrument_id"], ["instruments.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "order_id",
            "instrument_id",
            name="uq_order_item_components_order_instrument",
        ),
    )
    op.create_index(
        "ix_order_item_components_order_item_id",
        "order_item_components",
        ["order_item_id"],
    )
    op.create_index(
        "ix_order_item_components_order_id",
        "order_item_components",
        ["order_id"],
    )
    op.create_index(
        "ix_order_item_components_instrument_id",
        "order_item_components",
        ["instrument_id"],
    )


def downgrade() -> None:
    """Drop the component snapshot table and its supporting constraint."""
    op.drop_index(
        "ix_order_item_components_instrument_id",
        table_name="order_item_components",
    )
    op.drop_index(
        "ix_order_item_components_order_id",
        table_name="order_item_components",
    )
    op.drop_index(
        "ix_order_item_components_order_item_id",
        table_name="order_item_components",
    )
    op.drop_table("order_item_components")
    op.drop_constraint(
        "uq_order_items_id_order_id",
        "order_items",
        type_="unique",
    )
