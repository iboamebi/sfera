"""Add composite instrument type capability.

Revision ID: c8d1f6a2b940
Revises: b7e9c2a4d610
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "c8d1f6a2b940"
down_revision: str | Sequence[str] | None = "b7e9c2a4d610"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Add the composite flag; existing instrument types remain non-composite."""
    op.add_column(
        "instrument_types",
        sa.Column(
            "is_composite",
            sa.Boolean(),
            nullable=False,
            server_default=sa.false(),
        ),
    )


def downgrade() -> None:
    """Remove the composite flag."""
    op.drop_column("instrument_types", "is_composite")
