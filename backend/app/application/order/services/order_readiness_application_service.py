"""Application service for order readiness confirmation."""

from uuid import UUID, uuid4

from app.application.authorization.authorization import require_role
from app.application.order.exceptions import OrderNotFoundApplicationError
from app.application.order.queries.order_readiness import (
    OrderReadiness,
    evaluate_order_readiness,
)
from app.domains.order.repositories.order_readiness_repository import (
    OrderReadinessRepository,
)
from app.domains.order.repositories.order_repository import OrderRepository
from app.domains.order.value_objects.order_status import OrderStatus
from app.domains.user.entities.user import User
from app.domains.user.value_objects.user_role import UserRole
from app.shared.audit.models import AuditOperation, AuditRecord
from app.shared.audit.repositories.audit_operation_repository import (
    AuditOperationRepository,
)
from app.shared.audit.repositories.audit_repository import AuditRepository
from app.shared.unit_of_work.unit_of_work import UnitOfWork


class OrderReadinessBlockedApplicationError(Exception):
    """Raised when one or more requested operations block readiness."""

    def __init__(self, blockers: tuple[str, ...]) -> None:
        self.blockers = blockers
        super().__init__("Order is not ready for issue")


class OrderReadinessApplicationService:
    """Evaluates readiness and records an explicit employee confirmation."""

    def __init__(
        self,
        order_repository: OrderRepository,
        readiness_repository: OrderReadinessRepository,
        unit_of_work: UnitOfWork,
        audit_operation_repository: AuditOperationRepository,
        audit_repository: AuditRepository,
    ) -> None:
        self._orders = order_repository
        self._readiness = readiness_repository
        self._uow = unit_of_work
        self._audit_operations = audit_operation_repository
        self._audit = audit_repository

    def get(self, order_id: UUID) -> OrderReadiness:
        order = self._orders.get(order_id)
        if order is None:
            raise OrderNotFoundApplicationError
        requested = {item.id: item.requested_operations for item in order.items}
        item_labels = {
            item.id: f"Позиция №{index}"
            for index, item in enumerate(order.items, start=1)
        }
        result = evaluate_order_readiness(
            order_id,
            requested,
            self._readiness.list_executions(order_id),
            item_labels,
        )
        if order.status != OrderStatus.IN_WORK:
            return OrderReadiness(
                order_id=order_id,
                can_confirm=False,
                blockers=(
                    f"Подтверждение недоступно при статусе {order.status.value}",
                ),
            )
        return result

    def confirm(self, order_id: UUID, user: User) -> OrderReadiness:
        require_role(user, UserRole.TECHNICIAN, UserRole.METROLOGIST, UserRole.ADMIN)
        with self._uow:
            order = self._orders.get_for_update(order_id)
            if order is None:
                raise OrderNotFoundApplicationError
            if order.status != OrderStatus.IN_WORK:
                raise OrderReadinessBlockedApplicationError(
                    (f"Подтверждение недоступно при статусе {order.status.value}",)
                )

            requested = {item.id: item.requested_operations for item in order.items}
            item_labels = {
                item.id: f"Позиция №{index}"
                for index, item in enumerate(order.items, start=1)
            }
            readiness = evaluate_order_readiness(
                order_id,
                requested,
                self._readiness.list_executions(order_id),
                item_labels,
            )
            if not readiness.can_confirm:
                raise OrderReadinessBlockedApplicationError(readiness.blockers)

            old_status = order.status.value
            order.confirm_readiness()
            self._orders.save(order)

            operation = AuditOperation(
                operation_id=uuid4(),
                initiated_by=user.id,
            )
            self._audit_operations.save(operation)
            self._audit.save(
                AuditRecord(
                    operation_id=operation.operation_id,
                    actor_id=user.id,
                    action="order.readiness_confirmed",
                    entity_type="order",
                    entity_id=order.id,
                    changes={
                        "status": {
                            "old": old_status,
                            "new": order.status.value,
                        },
                    },
                )
            )

        return OrderReadiness(
            order_id=order_id,
            can_confirm=False,
            blockers=(),
        )
