"""Read data required to evaluate order operation readiness."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.domains.order.value_objects.order_item_operation import OrderItemOperation


@dataclass(frozen=True)
class OrderOperationExecution:
    """One persisted execution of an operation requested by an order item."""

    id: UUID
    order_item_id: UUID
    operation: OrderItemOperation
    status: str
    completed: bool
    created_at: datetime
