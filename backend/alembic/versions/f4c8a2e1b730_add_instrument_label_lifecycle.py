"""Add instrument label lifecycle state.

Revision ID: f4c8a2e1b730
Revises: e4b7c2a91d60
Create Date: 2026-11-28
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "f4c8a2e1b730"
down_revision: str | Sequence[str] | None = "e4b7c2a91d60"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Add explicit lifecycle state and allow unbound labels."""

    label_status = sa.Enum(
        "AVAILABLE",
        "BOUND",
        "REPLACED",
        "VOIDED",
        name="labelstatus",
    )
    label_status.create(op.get_bind(), checkfirst=True)

    op.add_column(
        "instrument_labels",
        sa.Column("status", label_status, nullable=True),
    )
    op.execute(
        "UPDATE instrument_labels SET status = "
        "(CASE WHEN is_active THEN 'BOUND' ELSE 'REPLACED' END)::labelstatus"
    )
    op.alter_column("instrument_labels", "status", nullable=False)

    op.alter_column(
        "instrument_labels",
        "instrument_id",
        existing_type=sa.UUID(),
        nullable=True,
    )

    op.drop_column("instrument_labels", "replacement_reason")
    op.drop_column("instrument_labels", "is_active")

    op.create_check_constraint(
        "ck_instrument_labels_status_instrument",
        "instrument_labels",
        "(status = 'AVAILABLE' AND instrument_id IS NULL) "
        "OR (status IN ('BOUND', 'REPLACED') AND instrument_id IS NOT NULL) "
        "OR (status = 'VOIDED' AND instrument_id IS NULL)",
    )


def downgrade() -> None:
    """Restore the previous instrument label schema."""

    op.drop_constraint(
        "ck_instrument_labels_status_instrument",
        "instrument_labels",
        type_="check",
    )

    op.add_column(
        "instrument_labels",
        sa.Column("is_active", sa.Boolean(), nullable=True),
    )
    op.add_column(
        "instrument_labels",
        sa.Column("replacement_reason", sa.Text(), nullable=True),
    )

    op.execute(
        "UPDATE instrument_labels SET is_active = "
        "CASE WHEN status = 'BOUND' THEN TRUE ELSE FALSE END"
    )
    op.alter_column("instrument_labels", "is_active", nullable=False)

    op.alter_column(
        "instrument_labels",
        "instrument_id",
        existing_type=sa.UUID(),
        nullable=False,
    )

    op.drop_column("instrument_labels", "status")
    op.execute("DROP TYPE labelstatus")
