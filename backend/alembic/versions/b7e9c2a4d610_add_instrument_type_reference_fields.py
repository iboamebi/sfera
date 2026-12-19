"""Add battery replacement capability and Description of Type reference.

Revision ID: b7e9c2a4d610
Revises: f4c8a2e1b730
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "b7e9c2a4d610"
down_revision: str | Sequence[str] | None = "f4c8a2e1b730"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Add optional instrument type reference fields."""
    op.add_column(
        "instrument_types",
        sa.Column(
            "battery_replacement_allowed",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )
    op.add_column(
        "instrument_types",
        sa.Column("description_type_number", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "instrument_types",
        sa.Column("description_type_version", sa.String(length=100), nullable=True),
    )
    op.add_column(
        "instrument_types",
        sa.Column("description_type_date", sa.Date(), nullable=True),
    )
    op.add_column(
        "instrument_types",
        sa.Column("description_type_url", sa.String(length=2048), nullable=True),
    )


def downgrade() -> None:
    """Remove instrument type reference fields."""
    op.drop_column("instrument_types", "description_type_url")
    op.drop_column("instrument_types", "description_type_date")
    op.drop_column("instrument_types", "description_type_version")
    op.drop_column("instrument_types", "description_type_number")
    op.drop_column("instrument_types", "battery_replacement_allowed")
