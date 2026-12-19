"""
Tests for Order application service.
"""

from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest

from app.application.authorization.authorization import AuthorizationError
from app.application.order.commands.add_order_item import AddOrderItemCommand
from app.application.order.commands.assign_order_item_instrument import (
    AssignOrderItemInstrumentCommand,
)
from app.application.order.commands.create_order import CreateOrderCommand
from app.application.order.commands.register_order import RegisterOrderCommand
from app.application.order.commands.update_order import UpdateOrderCommand
from app.application.order.exceptions import (
    InstrumentAlreadyInActiveOrderApplicationError,
    InstrumentAlreadyInOrderApplicationError,
    InstrumentCustomerMismatchApplicationError,
)
from app.application.order.services.order_application_service import (
    OrderApplicationService,
)
from app.domains.customer.entities.customer import Customer
from app.domains.instrument_type.entities.instrument_type import InstrumentType
from app.domains.order.exceptions.order_exception import OrderException
from app.domains.customer.repositories.customer_repository import CustomerRepository
from app.domains.device.entities.device import Device
from app.domains.device.repositories.device_repository import DeviceRepository
from app.domains.device.value_objects.serial_number import SerialNumber
from app.domains.order.entities.order import Order
from app.domains.order.entities.order_item import OrderItem
from app.domains.order.repositories.order_repository import OrderRepository
from app.domains.order.value_objects.order_status import (
    CONFLICTING_INSTRUMENT_ORDER_STATUSES,
    OrderStatus,
)
from app.domains.user.entities.user import User
from app.domains.user.value_objects.user_role import UserRole
from app.shared.audit.models import AuditOperation, AuditRecord
from app.shared.audit.repositories.audit_operation_repository import (
    AuditOperationRepository,
)
from app.shared.audit.repositories.audit_repository import AuditRepository
from app.shared.unit_of_work.unit_of_work import UnitOfWork


class FakeUnitOfWork(UnitOfWork):
    """Fake unit of work for application-service tests."""

    def __init__(self) -> None:
        self.registered_operation_ids: list[UUID | None] = []

    def commit(self) -> None:
        pass

    def rollback(self) -> None:
        pass

    def register_aggregate(
        self,
        aggregate: object,
        operation_id: UUID | None = None,
    ) -> None:
        self.registered_operation_ids.append(operation_id)


class FakeAuditOperationRepository(AuditOperationRepository):
    """Fake audit-operation repository for application-service tests."""

    def __init__(self) -> None:
        self.items: list[AuditOperation] = []

    def save(self, operation: AuditOperation) -> None:
        self.items.append(operation)


class FakeAuditRepository(AuditRepository):
    """Fake audit-record repository for application-service tests."""

    def __init__(self) -> None:
        self.items: list[AuditRecord] = []

    def save(self, record: AuditRecord) -> None:
        self.items.append(record)


class FakeCustomerRepository(CustomerRepository):
    """Fake customer repository for application-service tests."""

    def __init__(self) -> None:
        self._customers: dict[UUID, Customer] = {}

    def get(
        self,
        customer_id: UUID,
        include_archived: bool = False,
    ) -> Customer | None:
        customer = self._customers.get(customer_id)
        if customer is None or (customer.archived and not include_archived):
            return None
        return customer

    def get_all(self, include_archived: bool = False) -> list[Customer]:
        return [
            customer
            for customer in self._customers.values()
            if include_archived or not customer.archived
        ]

    def save(self, customer: Customer) -> Customer:
        self._customers[customer.id] = customer
        return customer


class FakeDeviceRepository(DeviceRepository):
    def __init__(self, device: Device | None = None) -> None:
        self.devices: dict[UUID, Device] = {}
        if device is not None:
            self.devices[device.id] = device

    def get(self, device_id: UUID) -> Device | None:
        return self.devices.get(device_id)

    def list(self) -> list[Device]:
        return list(self.devices.values())

    def exists_by_customer_type_and_serial_number(
        self,
        customer_id: UUID,
        instrument_type_id: UUID,
        serial_number: str,
        exclude_device_id: UUID | None = None,
    ) -> bool:
        normalized_serial = serial_number.strip().casefold()
        return any(
            device.id != exclude_device_id
            and device.customer_id == customer_id
            and device.instrument_type_id == instrument_type_id
            and device.serial_number.value.casefold() == normalized_serial
            for device in self.devices.values()
        )

    def save(self, device: Device) -> None:
        self.devices[device.id] = device


class FakeInstrumentTypeRepository:
    """Fake instrument-type repository for composite-order tests."""

    def __init__(self, instrument_types: dict[UUID, InstrumentType]) -> None:
        self.instrument_types = instrument_types

    def get(self, instrument_type_id: UUID) -> InstrumentType | None:
        return self.instrument_types.get(instrument_type_id)


class FakeOrderRepository(OrderRepository):
    """Fake order repository for application-service tests."""

    def __init__(self) -> None:
        self._orders: dict[UUID, Order] = {}

    def get(self, order_id: UUID) -> Order | None:
        return self._orders.get(order_id)

    def get_by_order_item_id(self, order_item_id: UUID) -> Order | None:
        """Get the order containing an order item."""
        return next(
            (
                order
                for order in self._orders.values()
                if any(item.id == order_item_id for item in order.items)
            ),
            None,
        )

    def list(self) -> list[Order]:
        return list(self._orders.values())

    def has_conflicting_order_for_instrument(
        self,
        instrument_id: UUID,
        exclude_order_id: UUID,
    ) -> bool:
        return any(
            order.id != exclude_order_id
            and order.status in CONFLICTING_INSTRUMENT_ORDER_STATUSES
            and any(
                item.instrument_id == instrument_id
                or instrument_id in item.component_instrument_ids
                for item in order.items
            )
            for order in self._orders.values()
        )

    def save(self, order: Order) -> None:
        self._orders[order.id] = order


def make_operator() -> User:
    """Create an operator user for tests."""
    return User(
        id=uuid4(),
        username="test-operator",
        password_hash="hash",
        role=UserRole.OPERATOR,
    )


def make_customer(customer_id: UUID) -> Customer:
    """Create a customer with a deterministic organization context."""
    return Customer(
        id=customer_id,
        name="Test customer",
    )


def make_service(
    device: Device | None = None,
) -> tuple[
    OrderApplicationService,
    FakeOrderRepository,
    FakeCustomerRepository,
    FakeUnitOfWork,
    FakeAuditOperationRepository,
    FakeAuditRepository,
]:
    """Create an order service with all required fake dependencies."""
    repository = FakeOrderRepository()
    customer_repository = FakeCustomerRepository()
    uow = FakeUnitOfWork()
    audit_operation_repository = FakeAuditOperationRepository()
    audit_repository = FakeAuditRepository()
    device_repository = FakeDeviceRepository(device)
    service = OrderApplicationService(
        repository,
        customer_repository,
        device_repository,
        uow,
        audit_operation_repository,
        audit_repository,
    )
    return (
        service,
        repository,
        customer_repository,
        uow,
        audit_operation_repository,
        audit_repository,
    )


def create_order(
    service: OrderApplicationService,
    customer_repository: FakeCustomerRepository,
    number: str,
) -> Order:
    """Create an order with a registered customer fixture."""
    customer_id = uuid4()
    customer_repository.save(make_customer(customer_id))
    return service.create(
        CreateOrderCommand(
            customer_id=customer_id,
            number=number,
        ),
        make_operator(),
    )


def test_create_register_order_flow():
    (
        service,
        _,
        customer_repository,
        uow,
        audit_operation_repository,
        audit_repository,
    ) = make_service()
    customer_id = uuid4()
    customer_repository.save(make_customer(customer_id))

    planned_issue_at = datetime(2026, 8, 20, 15, 30, tzinfo=UTC)
    comment = "Urgent order"

    order = service.create(
        CreateOrderCommand(
            customer_id=customer_id,
            number="10001",
            planned_issue_at=planned_issue_at,
            comment=comment,
        ),
        make_operator(),
    )

    assert order.id is not None
    assert order.number.value == "10001"
    assert order.customer_id == customer_id
    assert order.received_at is not None
    assert order.planned_issue_at == planned_issue_at
    assert order.comment == comment

    service.add_item(
        AddOrderItemCommand(order_id=order.id),
        make_operator(),
    )

    operator = make_operator()
    order = service.register(
        RegisterOrderCommand(order.id),
        operator,
    )

    assert len(order.items) == 1
    assert order.items[0].id is not None
    assert order.status.value == "REGISTERED"
    assert len(uow.registered_operation_ids) == 1
    assert isinstance(uow.registered_operation_ids[0], UUID)
    assert len(audit_operation_repository.items) == 1
    assert len(audit_repository.items) == 1

    operation = audit_operation_repository.items[0]
    record = audit_repository.items[0]
    assert operation.operation_id == uow.registered_operation_ids[0]
    assert operation.initiated_by == operator.id
    assert record.operation_id == operation.operation_id
    assert record.actor_id == operator.id
    assert record.action == "order.registered"
    assert record.entity_type == "order"
    assert record.entity_id == order.id
    assert record.changes["status"] == {
        "old": "NEW",
        "new": "REGISTERED",
    }


def test_create_order_rejects_unauthorized_user():
    service, repository, _, _, _, _ = make_service()

    with pytest.raises(AuthorizationError, match="not authorized"):
        service.create(
            CreateOrderCommand(
                customer_id=uuid4(),
                number="10003",
            ),
            User(
                id=uuid4(),
                username="test-user",
                password_hash="hash",
                role=UserRole.WAREHOUSE,
            ),
        )

    assert repository.list() == []


def test_register_order_rejects_unauthorized_user():
    service, repository, customer_repository, _, _, _ = make_service()
    customer_id = uuid4()
    customer_repository.save(make_customer(customer_id))
    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10004"),
        make_operator(),
    )

    user = User(
        id=uuid4(),
        username="test-user",
        password_hash="hash",
        role=UserRole.WAREHOUSE,
    )

    with pytest.raises(AuthorizationError, match="not authorized"):
        service.register(RegisterOrderCommand(order.id), user)

    assert order.status.value == "NEW"
    assert repository.get(order.id) is order


def test_add_order_item_rejects_unauthorized_user():
    service, repository, customer_repository, _, _, _ = make_service()
    customer_id = uuid4()
    customer_repository.save(make_customer(customer_id))
    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10005"),
        make_operator(),
    )

    user = User(
        id=uuid4(),
        username="test-user",
        password_hash="hash",
        role=UserRole.WAREHOUSE,
    )

    with pytest.raises(AuthorizationError, match="not authorized"):
        service.add_item(AddOrderItemCommand(order_id=order.id), user)

    assert order.items == []
    assert repository.get(order.id) is order


def test_update_order_rejects_unauthorized_user():
    service, repository, customer_repository, _, _, _ = make_service()
    customer_id = uuid4()
    customer_repository.save(make_customer(customer_id))
    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10006"),
        make_operator(),
    )

    user = User(
        id=uuid4(),
        username="test-user",
        password_hash="hash",
        role=UserRole.WAREHOUSE,
    )
    planned_issue_at = datetime(2026, 8, 21, 10, 0, tzinfo=UTC)

    with pytest.raises(AuthorizationError, match="not authorized"):
        service.update(
            UpdateOrderCommand(
                order_id=order.id,
                planned_issue_at=planned_issue_at,
                comment="Unauthorized update",
            ),
            user,
        )

    assert order.planned_issue_at is None
    assert order.comment is None
    assert repository.get(order.id) is order


def test_update_order_details():
    service, repository, customer_repository, _, _, _ = make_service()
    customer_id = uuid4()
    customer_repository.save(make_customer(customer_id))
    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10002"),
        make_operator(),
    )

    planned_issue_at = datetime(2026, 8, 21, 10, 0, tzinfo=UTC)
    comment = "Updated order"

    updated_order = service.update(
        UpdateOrderCommand(
            order_id=order.id,
            planned_issue_at=planned_issue_at,
            comment=comment,
        ),
        make_operator(),
    )

    assert updated_order.id == order.id
    assert updated_order.planned_issue_at == planned_issue_at
    assert updated_order.comment == comment
    assert repository.get(order.id) is updated_order


def test_add_order_item_rejects_instrument_in_another_active_order():
    customer_id = uuid4()
    instrument = Device(
        id=uuid4(),
        instrument_type_id=uuid4(),
        customer_id=customer_id,
        serial_number=SerialNumber("SN-ACTIVE"),
    )
    service, repository, customer_repository, _, _, _ = make_service(instrument)
    customer_repository.save(make_customer(customer_id))

    existing_order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10007"),
        make_operator(),
    )
    existing_order.add_item(OrderItem(id=uuid4(), instrument_id=instrument.id))
    existing_order.status = OrderStatus.REGISTERED
    repository.save(existing_order)

    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10008"),
        make_operator(),
    )

    with pytest.raises(InstrumentAlreadyInActiveOrderApplicationError):
        service.add_item(
            AddOrderItemCommand(
                order_id=order.id,
                instrument_id=instrument.id,
            ),
            make_operator(),
        )


def test_add_order_item_rejects_instrument_from_another_customer():
    customer_id = uuid4()
    instrument = Device(
        id=uuid4(),
        instrument_type_id=uuid4(),
        customer_id=uuid4(),
        serial_number=SerialNumber("SN-OTHER-CUSTOMER"),
    )
    service, _, customer_repository, _, _, _ = make_service(instrument)
    customer_repository.save(make_customer(customer_id))
    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10017"),
        make_operator(),
    )

    with pytest.raises(InstrumentCustomerMismatchApplicationError):
        service.add_item(
            AddOrderItemCommand(order_id=order.id, instrument_id=instrument.id),
            make_operator(),
        )

    assert order.items == []


def test_add_order_item_rejects_unknown_instrument():
    service, _, customer_repository, _, _, _ = make_service()
    order = create_order(service, customer_repository, "10018")

    with pytest.raises(InstrumentCustomerMismatchApplicationError):
        service.add_item(
            AddOrderItemCommand(order_id=order.id, instrument_id=uuid4()),
            make_operator(),
        )

    assert order.items == []


def test_add_order_item_rejects_duplicate_serial_within_same_order():
    customer_id = uuid4()
    existing_device = Device(
        id=uuid4(),
        instrument_type_id=uuid4(),
        customer_id=customer_id,
        serial_number=SerialNumber("SN-DUPLICATE"),
    )
    candidate_device = Device(
        id=uuid4(),
        instrument_type_id=uuid4(),
        customer_id=customer_id,
        serial_number=SerialNumber(" sn-duplicate "),
    )
    service, repository, customer_repository, _, _, _ = make_service(candidate_device)
    service._device_repository.save(existing_device)
    customer_repository.save(make_customer(customer_id))
    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10015"),
        make_operator(),
    )
    order.add_item(OrderItem(id=uuid4(), instrument_id=existing_device.id))
    repository.save(order)

    with pytest.raises(InstrumentAlreadyInOrderApplicationError):
        service.add_item(
            AddOrderItemCommand(order_id=order.id, instrument_id=candidate_device.id),
            make_operator(),
        )

    assert len(order.items) == 1


def test_assign_order_item_rejects_duplicate_serial_within_same_order():
    customer_id = uuid4()
    existing_device = Device(
        id=uuid4(),
        instrument_type_id=uuid4(),
        customer_id=customer_id,
        serial_number=SerialNumber("SN-DUPLICATE"),
    )
    candidate_device = Device(
        id=uuid4(),
        instrument_type_id=uuid4(),
        customer_id=customer_id,
        serial_number=SerialNumber("sn-duplicate"),
    )
    service, repository, customer_repository, _, _, _ = make_service(candidate_device)
    service._device_repository.save(existing_device)
    customer_repository.save(make_customer(customer_id))
    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10016"),
        make_operator(),
    )
    order.add_item(OrderItem(id=uuid4(), instrument_id=existing_device.id))
    order.add_item(OrderItem(id=uuid4()))
    repository.save(order)

    with pytest.raises(InstrumentAlreadyInOrderApplicationError):
        service.assign_item_instrument(
            AssignOrderItemInstrumentCommand(
                order_id=order.id,
                item_id=order.items[1].id,
                instrument_id=candidate_device.id,
            ),
            make_operator(),
        )

    assert order.items[1].instrument_id is None


def test_add_order_item_creates_separate_items_for_group_quantity():
    service, _, customer_repository, _, _, _ = make_service()
    order = create_order(service, customer_repository, "10011")
    instrument_type_id = uuid4()

    service.add_item(
        AddOrderItemCommand(
            order_id=order.id,
            instrument_type_id=instrument_type_id,
            quantity=3,
        ),
        make_operator(),
    )

    assert len(order.items) == 3
    assert all(item.quantity == 1 for item in order.items)
    assert all(item.instrument_type_id == instrument_type_id for item in order.items)
    assert all(item.instrument_id is None for item in order.items)
    assert len({item.id for item in order.items}) == 3


def test_add_order_item_allows_instrument_after_order_completed():
    customer_id = uuid4()
    instrument = Device(
        id=uuid4(),
        instrument_type_id=uuid4(),
        customer_id=customer_id,
        serial_number=SerialNumber("SN-COMPLETED"),
    )
    service, repository, customer_repository, _, _, _ = make_service(instrument)
    customer_repository.save(make_customer(customer_id))

    completed_order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10009"),
        make_operator(),
    )
    completed_order.add_item(OrderItem(id=uuid4(), instrument_id=instrument.id))
    completed_order.status = OrderStatus.COMPLETED
    repository.save(completed_order)

    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10010"),
        make_operator(),
    )

    service.add_item(
        AddOrderItemCommand(
            order_id=order.id,
            instrument_id=instrument.id,
        ),
        make_operator(),
    )

    assert len(order.items) == 1
    assert order.items[0].instrument_id == instrument.id


def test_assign_order_item_rejects_instrument_from_another_customer():
    customer_id = uuid4()
    other_customer_id = uuid4()
    instrument_id = uuid4()
    device = Device(
        id=instrument_id,
        instrument_type_id=uuid4(),
        customer_id=other_customer_id,
        serial_number=SerialNumber("SN-001"),
    )
    service, repository, customer_repository, _, _, _ = make_service(device)
    customer_repository.save(make_customer(customer_id))
    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10012"),
        make_operator(),
    )
    service.add_item(AddOrderItemCommand(order_id=order.id), make_operator())
    item_id = order.items[0].id

    with pytest.raises(InstrumentCustomerMismatchApplicationError):
        service.assign_item_instrument(
            AssignOrderItemInstrumentCommand(
                order_id=order.id,
                item_id=item_id,
                instrument_id=instrument_id,
            ),
            make_operator(),
        )

    assert repository.get(order.id).items[0].instrument_id is None


def test_registered_order_allows_adding_reserved_items():
    service, repository, customer_repository, _, _, _ = make_service()
    order = create_order(service, customer_repository, "10013")
    service.add_item(AddOrderItemCommand(order_id=order.id), make_operator())
    service.register(RegisterOrderCommand(order.id), make_operator())

    updated_order = service.add_item(
        AddOrderItemCommand(
            order_id=order.id,
            instrument_type_id=uuid4(),
            quantity=2,
        ),
        make_operator(),
    )

    assert updated_order.status == OrderStatus.REGISTERED
    assert len(updated_order.items) == 3
    assert repository.get(order.id) is updated_order


def test_registered_order_allows_assigning_reserved_item():
    customer_id = uuid4()
    instrument_id = uuid4()
    device = Device(
        id=instrument_id,
        instrument_type_id=uuid4(),
        customer_id=customer_id,
        serial_number=SerialNumber("SN-REGISTERED"),
    )
    service, repository, customer_repository, _, _, _ = make_service(device)
    customer_repository.save(make_customer(customer_id))
    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="10014"),
        make_operator(),
    )
    service.add_item(AddOrderItemCommand(order_id=order.id), make_operator())
    service.register(RegisterOrderCommand(order.id), make_operator())

    updated_order = service.assign_item_instrument(
        AssignOrderItemInstrumentCommand(
            order_id=order.id,
            item_id=order.items[0].id,
            instrument_id=instrument_id,
        ),
        make_operator(),
    )

    assert updated_order.status == OrderStatus.REGISTERED
    assert updated_order.items[0].instrument_id == instrument_id
    assert repository.get(order.id) is updated_order



def _configure_composite_service(
    service: OrderApplicationService,
    instrument_type_id: UUID,
    *,
    is_composite: bool = True,
) -> None:
    service._instrument_type_repository = FakeInstrumentTypeRepository(
        {
            instrument_type_id: InstrumentType(
                id=instrument_type_id,
                name="Composite instrument",
                is_composite=is_composite,
            )
        }
    )


def test_composite_order_item_candidates_are_limited_to_same_site() -> None:
    customer_id = uuid4()
    site_id = uuid4()
    composite_type_id = uuid4()
    parent = Device(
        id=uuid4(),
        instrument_type_id=composite_type_id,
        customer_id=customer_id,
        site_id=site_id,
        serial_number=SerialNumber("PARENT-001"),
    )
    same_site_sensor = Device(
        id=uuid4(),
        instrument_type_id=uuid4(),
        customer_id=customer_id,
        site_id=site_id,
        serial_number=SerialNumber("SENSOR-001"),
    )
    other_site_sensor = Device(
        id=uuid4(),
        instrument_type_id=uuid4(),
        customer_id=customer_id,
        site_id=uuid4(),
        serial_number=SerialNumber("SENSOR-002"),
    )
    service, repository, customer_repository, _, _, _ = make_service(parent)
    service._device_repository.save(same_site_sensor)
    service._device_repository.save(other_site_sensor)
    _configure_composite_service(service, composite_type_id)
    customer_repository.save(make_customer(customer_id))
    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="CMP-001"),
        make_operator(),
    )
    item = OrderItem(id=uuid4(), instrument_id=parent.id)
    order.add_item(item)
    repository.save(order)

    candidates = service.get_item_component_candidates(
        order.id,
        item.id,
        make_operator(),
    )

    assert [candidate.id for candidate in candidates] == [same_site_sensor.id]


def test_set_composite_order_item_components_saves_order_snapshot() -> None:
    customer_id = uuid4()
    site_id = uuid4()
    composite_type_id = uuid4()
    parent = Device(
        id=uuid4(),
        instrument_type_id=composite_type_id,
        customer_id=customer_id,
        site_id=site_id,
        serial_number=SerialNumber("PARENT-002"),
    )
    sensor = Device(
        id=uuid4(),
        instrument_type_id=uuid4(),
        customer_id=customer_id,
        site_id=site_id,
        serial_number=SerialNumber("SENSOR-003"),
    )
    service, repository, customer_repository, _, _, _ = make_service(parent)
    service._device_repository.save(sensor)
    _configure_composite_service(service, composite_type_id)
    customer_repository.save(make_customer(customer_id))
    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="CMP-002"),
        make_operator(),
    )
    item = OrderItem(id=uuid4(), instrument_id=parent.id)
    order.add_item(item)
    repository.save(order)

    updated = service.set_item_components(
        order.id,
        item.id,
        [sensor.id],
        make_operator(),
    )

    assert updated.items[0].component_instrument_ids == [sensor.id]
    assert repository.get(order.id).items[0].component_instrument_ids == [sensor.id]


def test_set_composite_order_item_components_rejects_another_site() -> None:
    customer_id = uuid4()
    composite_type_id = uuid4()
    parent = Device(
        id=uuid4(),
        instrument_type_id=composite_type_id,
        customer_id=customer_id,
        site_id=uuid4(),
        serial_number=SerialNumber("PARENT-003"),
    )
    sensor = Device(
        id=uuid4(),
        instrument_type_id=uuid4(),
        customer_id=customer_id,
        site_id=uuid4(),
        serial_number=SerialNumber("SENSOR-004"),
    )
    service, repository, customer_repository, _, _, _ = make_service(parent)
    service._device_repository.save(sensor)
    _configure_composite_service(service, composite_type_id)
    customer_repository.save(make_customer(customer_id))
    order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="CMP-003"),
        make_operator(),
    )
    item = OrderItem(id=uuid4(), instrument_id=parent.id)
    order.add_item(item)
    repository.save(order)

    with pytest.raises(OrderException, match="тому же заказчику и узлу"):
        service.set_item_components(
            order.id,
            item.id,
            [sensor.id],
            make_operator(),
        )

    assert item.component_instrument_ids == []



def test_composite_component_cannot_be_used_in_another_active_order() -> None:
    customer_id = uuid4()
    site_id = uuid4()
    composite_type_id = uuid4()
    parent = Device(
        id=uuid4(),
        instrument_type_id=composite_type_id,
        customer_id=customer_id,
        site_id=site_id,
        serial_number=SerialNumber("PARENT-004"),
    )
    sensor = Device(
        id=uuid4(),
        instrument_type_id=uuid4(),
        customer_id=customer_id,
        site_id=site_id,
        serial_number=SerialNumber("SENSOR-005"),
    )
    service, repository, customer_repository, _, _, _ = make_service(parent)
    service._device_repository.save(sensor)
    _configure_composite_service(service, composite_type_id)
    customer_repository.save(make_customer(customer_id))

    active_order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="CMP-004"),
        make_operator(),
    )
    active_parent = OrderItem(id=uuid4(), instrument_id=uuid4())
    active_parent.component_instrument_ids = [sensor.id]
    active_order.add_item(active_parent)
    active_order.status = OrderStatus.REGISTERED
    repository.save(active_order)

    target_order = service.create(
        CreateOrderCommand(customer_id=customer_id, number="CMP-005"),
        make_operator(),
    )
    target_item = OrderItem(id=uuid4(), instrument_id=parent.id)
    target_order.add_item(target_item)
    repository.save(target_order)

    with pytest.raises(InstrumentAlreadyInActiveOrderApplicationError):
        service.set_item_components(
            target_order.id,
            target_item.id,
            [sensor.id],
            make_operator(),
        )
