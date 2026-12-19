import uuid

from sqlalchemy import ForeignKey, ForeignKeyConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel


class OrderItemComponent(BaseModel):
    """Instrument selected as a component of a composite order item."""

    __tablename__ = "order_item_components"
    __table_args__ = (
        ForeignKeyConstraint(
            ["order_item_id", "order_id"],
            ["order_items.id", "order_items.order_id"],
            ondelete="CASCADE",
        ),
        UniqueConstraint(
            "order_id",
            "instrument_id",
            name="uq_order_item_components_order_instrument",
        ),
    )

    order_item_id: Mapped[uuid.UUID] = mapped_column(
        nullable=False,
        index=True,
    )

    order_id: Mapped[uuid.UUID] = mapped_column(
        nullable=False,
        index=True,
    )

    instrument_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("instruments.id"),
        nullable=False,
        index=True,
    )

    order_item = relationship(
        "OrderItem",
        back_populates="components",
    )

    instrument = relationship("Instrument")
