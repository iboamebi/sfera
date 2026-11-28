"""Order readiness evaluation."""

from dataclasses import dataclass
from uuid import UUID

from app.domains.order.read_models.order_operation_execution import (
    OrderOperationExecution,
)
from app.domains.order.value_objects.order_item_operation import OrderItemOperation


@dataclass(frozen=True)
class OrderReadiness:
    """Computed readiness state and human-readable blockers."""

    order_id: UUID
    can_confirm: bool
    blockers: tuple[str, ...]


def evaluate_order_readiness(
    order_id: UUID,
    requested_operations: dict[UUID, set[OrderItemOperation]],
    executions: list[OrderOperationExecution],
) -> OrderReadiness:
    """Evaluate every requested operation without stale records masking open work."""
    blockers: list[str] = []
    if not requested_operations:
        blockers.append("Заказ не содержит позиций")

    executions_by_key: dict[
        tuple[UUID, OrderItemOperation], list[OrderOperationExecution]
    ] = {}
    for execution in executions:
        key = (execution.order_item_id, execution.operation)
        executions_by_key.setdefault(key, []).append(execution)

    for item_id, operations in requested_operations.items():
        if not operations:
            blockers.append(f"Позиция {item_id}: не указаны заказанные операции")
            continue

        for operation in sorted(operations, key=lambda value: value.value):
            if operation == OrderItemOperation.SALE:
                blockers.append(
                    f"Позиция {item_id}: операция продажи ещё не реализована"
                )
                continue

            records = sorted(
                executions_by_key.get((item_id, operation), []),
                key=lambda value: (value.created_at, str(value.id)),
            )
            if not records:
                blockers.append(
                    f"Позиция {item_id}: нет выполнения операции {operation.value}"
                )
                continue

            open_records = [
                record
                for record in records
                if record.status
                in {
                    "CREATED",
                    "IN_PROGRESS",
                    "NEW",
                    "IN_WORK",
                    "WAITING",
                    "INCOMPLETE",
                }
            ]
            if open_records:
                blockers.append(
                    f"Позиция {item_id}: операция {operation.value} не завершена"
                )
                continue

            if not records[-1].completed:
                blockers.append(
                    f"Позиция {item_id}: последнее выполнение "
                    f"{operation.value} не завершено"
                )

    return OrderReadiness(
        order_id=order_id,
        can_confirm=not blockers,
        blockers=tuple(blockers),
    )
