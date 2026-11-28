from datetime import UTC, datetime, timedelta
from uuid import uuid4

from app.application.order.queries.order_readiness import evaluate_order_readiness
from app.domains.order.read_models.order_operation_execution import (
    OrderOperationExecution,
)
from app.domains.order.value_objects.order_item_operation import OrderItemOperation


def make_execution(
    item_id,
    operation,
    status,
    completed,
    created_at,
):
    return OrderOperationExecution(
        id=uuid4(),
        order_item_id=item_id,
        operation=operation,
        status=status,
        completed=completed,
        created_at=created_at,
    )


def test_readiness_requires_a_record_for_every_requested_operation():
    item_id = uuid4()

    result = evaluate_order_readiness(
        uuid4(),
        {item_id: {OrderItemOperation.VERIFICATION}},
        [],
    )

    assert result.can_confirm is False
    assert "нет выполнения операции verification" in result.blockers[0]


def test_active_execution_blocks_even_when_another_execution_is_completed():
    item_id = uuid4()
    now = datetime.now(UTC)

    result = evaluate_order_readiness(
        uuid4(),
        {item_id: {OrderItemOperation.REPAIR}},
        [
            make_execution(
                item_id,
                OrderItemOperation.REPAIR,
                "COMPLETED",
                True,
                now,
            ),
            make_execution(
                item_id,
                OrderItemOperation.REPAIR,
                "IN_WORK",
                False,
                now + timedelta(seconds=1),
            ),
        ],
    )

    assert result.can_confirm is False
    assert "не завершена" in result.blockers[0]


def test_latest_cancelled_execution_blocks_readiness():
    item_id = uuid4()
    now = datetime.now(UTC)

    result = evaluate_order_readiness(
        uuid4(),
        {item_id: {OrderItemOperation.VERIFICATION}},
        [
            make_execution(
                item_id,
                OrderItemOperation.VERIFICATION,
                "DECIDED",
                True,
                now,
            ),
            make_execution(
                item_id,
                OrderItemOperation.VERIFICATION,
                "CANCELLED",
                False,
                now + timedelta(seconds=1),
            ),
        ],
    )

    assert result.can_confirm is False
    assert "последнее выполнение" in result.blockers[0]


def test_cancelled_execution_does_not_block_after_a_new_completed_execution():
    item_id = uuid4()
    now = datetime.now(UTC)

    result = evaluate_order_readiness(
        uuid4(),
        {item_id: {OrderItemOperation.VERIFICATION}},
        [
            make_execution(
                item_id,
                OrderItemOperation.VERIFICATION,
                "CANCELLED",
                False,
                now,
            ),
            make_execution(
                item_id,
                OrderItemOperation.VERIFICATION,
                "DECIDED",
                True,
                now + timedelta(seconds=1),
            ),
        ],
    )

    assert result.can_confirm is True
    assert result.blockers == ()


def test_sale_always_blocks_until_sale_process_is_implemented():
    item_id = uuid4()

    result = evaluate_order_readiness(
        uuid4(),
        {item_id: {OrderItemOperation.SALE}},
        [],
    )

    assert result.can_confirm is False
    assert "продажи ещё не реализована" in result.blockers[0]


def test_empty_requested_operations_block_readiness():
    item_id = uuid4()

    result = evaluate_order_readiness(uuid4(), {item_id: set()}, [])

    assert result.can_confirm is False
    assert "не указаны заказанные операции" in result.blockers[0]
