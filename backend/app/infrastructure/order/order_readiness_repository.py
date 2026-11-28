"""SQLAlchemy order operation readiness repository."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.domains.order.read_models.order_operation_execution import (
    OrderOperationExecution,
)
from app.domains.order.repositories.order_readiness_repository import (
    OrderReadinessRepository,
)
from app.domains.order.value_objects.order_item_operation import OrderItemOperation
from app.models.diagnostic import Diagnostic
from app.models.order_item import OrderItem
from app.models.repair import Repair
from app.models.verification import Verification


class OrderReadinessRepositorySQLAlchemy(OrderReadinessRepository):
    """Loads persisted execution histories for order readiness checks."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def list_executions(self, order_id: UUID) -> list[OrderOperationExecution]:
        items = (
            self._session.query(OrderItem)
            .filter(OrderItem.order_id == order_id)
            .all()
        )
        item_ids = [item.id for item in items]
        if not item_ids:
            return []

        executions: list[OrderOperationExecution] = []

        verifications = (
            self._session.query(Verification)
            .filter(
                Verification.order_item_id.in_(item_ids),
                Verification.archived.is_(False),
            )
            .all()
        )
        for model in verifications:
            executions.append(
                OrderOperationExecution(
                    id=model.id,
                    order_item_id=model.order_item_id,
                    operation=OrderItemOperation.VERIFICATION,
                    status=model.status.value,
                    completed=(
                        model.status.value == "DECIDED"
                        and model.result is not None
                        and model.result.value == "SUITABLE"
                    ),
                    created_at=model.created_at,
                )
            )

        diagnostics = (
            self._session.query(Diagnostic)
            .filter(
                Diagnostic.order_item_id.in_(item_ids),
                Diagnostic.archived.is_(False),
            )
            .all()
        )
        for model in diagnostics:
            completed = bool(model.conclusion and model.conclusion.strip())
            executions.append(
                OrderOperationExecution(
                    id=model.id,
                    order_item_id=model.order_item_id,
                    operation=OrderItemOperation.DIAGNOSTIC,
                    status="COMPLETED" if completed else "INCOMPLETE",
                    completed=completed,
                    created_at=model.created_at,
                )
            )

        repairs = (
            self._session.query(Repair)
            .filter(
                Repair.order_item_id.in_(item_ids),
                Repair.archived.is_(False),
            )
            .all()
        )
        for model in repairs:
            executions.append(
                OrderOperationExecution(
                    id=model.id,
                    order_item_id=model.order_item_id,
                    operation=OrderItemOperation.REPAIR,
                    status=model.status.value,
                    completed=model.status.value == "COMPLETED",
                    created_at=model.created_at,
                )
            )

        return executions
