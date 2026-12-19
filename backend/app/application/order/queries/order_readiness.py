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


_OPERATION_LABELS = {
    OrderItemOperation.VERIFICATION: "поверка",
    OrderItemOperation.DIAGNOSTIC: "диагностика",
    OrderItemOperation.REPAIR: "ремонт",
    OrderItemOperation.SALE: "продажа",
    OrderItemOperation.BATTERY_REPLACEMENT: "замена элемента питания",
}


def evaluate_order_readiness(
    order_id: UUID,
    requested_operations: dict[UUID, set[OrderItemOperation]],
    executions: list[OrderOperationExecution],
    item_labels: dict[UUID, str] | None = None,
) -> OrderReadiness:
    """Evaluate every requested operation without stale records masking open work."""
    blockers: list[str] = []
    labels = item_labels or {}
    if not requested_operations:
        blockers.append("Заказ не содержит позиций")

    executions_by_key: dict[
        tuple[UUID, OrderItemOperation], list[OrderOperationExecution]
    ] = {}
    for execution in executions:
        key = (execution.order_item_id, execution.operation)
        executions_by_key.setdefault(key, []).append(execution)

    for item_id, operations in requested_operations.items():
        item_label = labels.get(item_id, "Позиция заказа")
        if not operations:
            blockers.append(f"{item_label}: не указаны заказанные операции")
            continue

        for operation in sorted(operations, key=lambda value: value.value):
            operation_label = _OPERATION_LABELS[operation]
            if operation in {
                OrderItemOperation.SALE,
                OrderItemOperation.BATTERY_REPLACEMENT,
            }:
                blockers.append(
                    f"{item_label}: операция «{operation_label}» ещё не реализована"
                )
                continue

            records = sorted(
                executions_by_key.get((item_id, operation), []),
                key=lambda value: (value.created_at, str(value.id)),
            )
            if not records:
                blockers.append(
                    f"{item_label}: нет выполнения операции «{operation_label}»"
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
                    f"{item_label}: операция «{operation_label}» не завершена"
                )
                continue

            if not records[-1].completed:
                blockers.append(
                    f"{item_label}: последнее выполнение операции "
                    f"«{operation_label}» не завершено"
                )

    return OrderReadiness(
        order_id=order_id,
        can_confirm=not blockers,
        blockers=tuple(blockers),
    )
