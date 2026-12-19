"""
SQLAlchemy implementation of OrderRepository.
"""

from uuid import UUID

from sqlalchemy.orm import Session

from app.domains.order.entities.order import Order as DomainOrder
from app.domains.order.repositories.order_repository import (
    OrderRepository,
)
from app.domains.order.value_objects.order_status import (
    CONFLICTING_INSTRUMENT_ORDER_STATUSES,
)
from app.infrastructure.mappers.order_mapper import OrderMapper
from app.models.order import Order as ORMOrder
from app.models.order_item import OrderItem as ORMOrderItem
from app.models.order_item_component import OrderItemComponent as ORMOrderItemComponent


class OrderRepositorySQLAlchemy(OrderRepository):
    """SQLAlchemy order repository."""

    def __init__(
        self,
        session: Session,
    ) -> None:
        self.session = session
        self.mapper = OrderMapper()

    def get(
        self,
        order_id: UUID,
    ) -> DomainOrder | None:
        """Get order by identifier."""
        model = self.session.query(ORMOrder).filter(ORMOrder.id == order_id).first()

        if model is None:
            return None

        return self.mapper.to_domain(model)

    def get_for_update(
        self,
        order_id: UUID,
    ) -> DomainOrder | None:
        """Get and lock an order row for a transaction."""
        model = (
            self.session.query(ORMOrder)
            .filter(ORMOrder.id == order_id)
            .with_for_update(of=ORMOrder)
            .first()
        )
        return self.mapper.to_domain(model) if model is not None else None

    def get_by_order_item_id_for_update(
        self,
        order_item_id: UUID,
    ) -> DomainOrder | None:
        """Lock the parent order row for an order item."""
        model = (
            self.session.query(ORMOrder)
            .join(ORMOrderItem, ORMOrderItem.order_id == ORMOrder.id)
            .filter(ORMOrderItem.id == order_item_id)
            .with_for_update(of=ORMOrder)
            .first()
        )
        return self.mapper.to_domain(model) if model is not None else None

    def get_by_order_item_id(
        self,
        order_item_id: UUID,
    ) -> DomainOrder | None:
        """Get the order containing an order item."""
        model = (
            self.session.query(ORMOrder)
            .join(ORMOrderItem, ORMOrderItem.order_id == ORMOrder.id)
            .filter(ORMOrderItem.id == order_item_id)
            .first()
        )

        if model is None:
            return None

        return self.mapper.to_domain(model)

    def list(
        self,
    ) -> list[DomainOrder]:
        """List orders."""
        models = self.session.query(ORMOrder).all()

        return [self.mapper.to_domain(model) for model in models]

    def has_conflicting_order_for_instrument(
        self,
        instrument_id: UUID,
        exclude_order_id: UUID,
    ) -> bool:
        """Check whether an instrument belongs to another active order."""

        active_statuses = [
            status.value for status in CONFLICTING_INSTRUMENT_ORDER_STATUSES
        ]
        primary_instrument_conflict = (
            self.session.query(ORMOrderItem.id)
            .join(ORMOrder)
            .filter(
                ORMOrderItem.instrument_id == instrument_id,
                ORMOrder.id != exclude_order_id,
                ORMOrder.status.in_(active_statuses),
            )
            .first()
            is not None
        )
        component_instrument_conflict = (
            self.session.query(ORMOrderItemComponent.id)
            .join(
                ORMOrder,
                ORMOrder.id == ORMOrderItemComponent.order_id,
            )
            .filter(
                ORMOrderItemComponent.instrument_id == instrument_id,
                ORMOrder.id != exclude_order_id,
                ORMOrder.status.in_(active_statuses),
            )
            .first()
            is not None
        )
        return primary_instrument_conflict or component_instrument_conflict

    def save(
        self,
        order: DomainOrder,
    ) -> None:
        """Save order."""
        model = self.session.query(ORMOrder).filter(ORMOrder.id == order.id).first()

        if model is None:
            model = ORMOrder(
                id=order.id,
            )

            self.session.add(model)

        self.mapper.to_model(
            order,
            model,
        )

        self.session.flush()
