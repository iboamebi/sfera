"""
Order aggregate root.
"""

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from app.domains.order.entities.order_item import OrderItem
from app.domains.order.events.order_registered import OrderRegistered
from app.domains.order.exceptions.order_exception import OrderException
from app.domains.order.value_objects.order_item_operation import OrderItemOperation
from app.domains.order.value_objects.order_number import OrderNumber
from app.domains.order.value_objects.order_status import OrderStatus
from app.shared.base.aggregate import AggregateRoot


@dataclass
class Order(AggregateRoot):
    """Order aggregate."""

    number: OrderNumber
    customer_id: UUID
    received_at: datetime

    planned_issue_at: datetime | None = None
    issued_at: datetime | None = None
    comment: str | None = None

    status: OrderStatus = OrderStatus.NEW
    archived: bool = False

    items: list[OrderItem] = field(default_factory=list)

    @classmethod
    def create(
        cls,
        *,
        id: UUID,
        number: OrderNumber,
        customer_id: UUID,
        received_at: datetime,
        planned_issue_at: datetime | None = None,
        comment: str | None = None,
    ) -> "Order":
        """Create a new Order aggregate."""

        return cls(
            id=id,
            number=number,
            customer_id=customer_id,
            received_at=received_at,
            planned_issue_at=planned_issue_at,
            comment=comment,
        )

    def _ensure_items_editable(self) -> None:
        """Allow order-item changes before production work starts."""

        if self.status not in {OrderStatus.NEW, OrderStatus.REGISTERED}:
            raise OrderException("Cannot modify items after order work has started")

    def add_item(self, item: OrderItem) -> None:
        """Add an item before production work starts."""

        self._ensure_items_editable()

        if item.instrument_id is not None and any(
            existing.instrument_id == item.instrument_id for existing in self.items
        ):
            raise OrderException("Instrument already exists in order")

        self.items.append(item)

    def update_item(
        self,
        item_id: UUID,
        requested_operations: set[OrderItemOperation],
    ) -> None:
        """Update an order item before production work starts."""

        self._ensure_items_editable()

        for item in self.items:
            if item.id == item_id:
                item.requested_operations = requested_operations
                return

        raise OrderException("Order item not found")

    def assign_instrument(
        self,
        item_id: UUID,
        instrument_id: UUID,
    ) -> None:
        """Assign an instrument to an unassigned item, including during work."""

        item = next((item for item in self.items if item.id == item_id), None)
        if item is None:
            raise OrderException("Order item not found")
        if self.status not in {
            OrderStatus.NEW,
            OrderStatus.REGISTERED,
            OrderStatus.IN_WORK,
        }:
            raise OrderException("Cannot assign instrument in current order status")
        if item.instrument_id is not None:
            raise OrderException("Order item already has an instrument")

        if any(
            item.instrument_id == instrument_id
            for item in self.items
            if item.id != item_id
        ):
            raise OrderException("Instrument already exists in order")

        item.instrument_id = instrument_id

    def remove_item(self, item_id: UUID) -> None:
        """Remove an order item before production work starts."""

        self._ensure_items_editable()

        for index, item in enumerate(self.items):
            if item.id == item_id:
                self.items.pop(index)
                return

        raise OrderException("Order item not found")

    def update_details(
        self,
        *,
        planned_issue_at: datetime | None = None,
        comment: str | None = None,
    ) -> None:
        """Update editable order details."""

        self.planned_issue_at = planned_issue_at
        self.comment = comment

    def start_work(self) -> None:
        """Move the order into active work."""

        if self.status == OrderStatus.IN_WORK:
            return
        if self.status not in {OrderStatus.NEW, OrderStatus.REGISTERED}:
            raise OrderException("Cannot start work for order in current status")
        self.status = OrderStatus.IN_WORK

    def confirm_readiness(self) -> None:
        """Confirm that all requested work is complete and ready for issue."""

        if self.status != OrderStatus.IN_WORK:
            raise OrderException(
                "Order is not in a state that allows readiness confirmation"
            )
        self.status = OrderStatus.COMPLETED

    def reopen_for_new_work(self) -> None:
        """Reopen a completed order when a new operation is registered."""

        if self.status == OrderStatus.COMPLETED:
            self.status = OrderStatus.IN_WORK
            return
        if self.status in {
            OrderStatus.ISSUED,
            OrderStatus.CLOSED,
            OrderStatus.CANCELLED,
        }:
            raise OrderException("Cannot add work to an issued or closed order")

    def register(self) -> None:
        """Register the order."""

        if not self.items:
            raise OrderException("Order must contain items")

        self.status = OrderStatus.REGISTERED
        self.add_event(OrderRegistered(order_id=self.id))
