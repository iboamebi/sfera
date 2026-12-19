from datetime import UTC, datetime, timedelta
from uuid import uuid4

from app.application.order.queries.order_readiness import evaluate_order_readiness
from app.domains.order.entities.order import Order
from app.domains.order.exceptions.order_exception import OrderException
from app.domains.order.read_models.order_operation_execution import (
    OrderOperationExecution,
)
from app.domains.order.value_objects.order_item_operation import OrderItemOperation
from app.domains.order.value_objects.order_number import OrderNumber
from app.domains.order.value_objects.order_status import OrderStatus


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
        {item_id: "Позиция №1"},
    )

    assert result.can_confirm is False
    assert result.blockers == ("Позиция №1: нет выполнения операции «поверка»",)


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
        {item_id: "Позиция №1"},
    )

    assert result.can_confirm is False
    assert "операция «ремонт» не завершена" in result.blockers[0]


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
        {item_id: "Позиция №1"},
    )

    assert result.can_confirm is False
    assert "последнее выполнение операции «поверка» не завершено" in result.blockers[0]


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
        {item_id: "Позиция №1"},
    )

    assert result.can_confirm is False
    assert "операция «продажа» ещё не реализована" in result.blockers[0]


def test_battery_replacement_blocks_until_execution_is_implemented():
    item_id = uuid4()

    result = evaluate_order_readiness(
        uuid4(),
        {item_id: {OrderItemOperation.BATTERY_REPLACEMENT}},
        [],
        {item_id: "Позиция №1"},
    )

    assert result.can_confirm is False
    assert (
        "Позиция №1: операция «замена элемента питания» ещё не реализована"
        in result.blockers
    )


def test_empty_requested_operations_block_readiness():
    item_id = uuid4()

    result = evaluate_order_readiness(
        uuid4(),
        {item_id: set()},
        [],
        {item_id: "Позиция №1"},
    )

    assert result.can_confirm is False
    assert "Позиция №1: не указаны заказанные операции" in result.blockers[0]


def make_order(status: OrderStatus) -> Order:
    return Order(
        id=uuid4(),
        number=OrderNumber("ORD-READY"),
        customer_id=uuid4(),
        received_at=datetime.now(UTC),
        status=status,
    )


def test_confirm_readiness_moves_in_work_order_to_completed():
    order = make_order(OrderStatus.IN_WORK)

    order.confirm_readiness()

    assert order.status == OrderStatus.COMPLETED


def test_confirm_readiness_rejects_order_outside_in_work():
    order = make_order(OrderStatus.WAITING)

    try:
        order.confirm_readiness()
    except OrderException:
        pass
    else:
        raise AssertionError("Expected readiness confirmation to be rejected")


def test_new_operation_reopens_completed_order():
    order = make_order(OrderStatus.COMPLETED)

    order.reopen_for_new_work()

    assert order.status == OrderStatus.IN_WORK


def test_new_operation_is_rejected_after_issue():
    order = make_order(OrderStatus.ISSUED)

    try:
        order.reopen_for_new_work()
    except OrderException:
        pass
    else:
        raise AssertionError("Expected new work to be rejected")
