"""Application service for Order."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.application.authorization.authorization import require_role
from app.application.context.operation_context import OperationContext
from app.application.customer.exceptions import CustomerNotFoundApplicationError
from app.application.order.commands.add_order_item import AddOrderItemCommand
from app.application.order.commands.assign_order_item_instrument import (
    AssignOrderItemInstrumentCommand,
)
from app.application.order.commands.create_order import CreateOrderCommand
from app.application.order.commands.delete_order_item import DeleteOrderItemCommand
from app.application.order.commands.register_order import RegisterOrderCommand
from app.application.order.commands.update_order import UpdateOrderCommand
from app.application.order.commands.update_order_item import UpdateOrderItemCommand
from app.application.order.exceptions import (
    InstrumentAlreadyInActiveOrderApplicationError,
    InstrumentAlreadyInOrderApplicationError,
    InstrumentCustomerMismatchApplicationError,
    OrderNotFoundApplicationError,
)
from app.domains.customer.repositories.customer_repository import CustomerRepository
from app.domains.device.entities.device import Device
from app.domains.device.repositories.device_repository import DeviceRepository
from app.domains.instrument_type.repositories.instrument_type_repository import (
    InstrumentTypeRepository,
)
from app.domains.order.entities.order import Order
from app.domains.order.entities.order_item import OrderItem
from app.domains.order.exceptions.order_exception import OrderException
from app.domains.order.repositories.order_repository import OrderRepository
from app.domains.order.value_objects.order_number import OrderNumber
from app.domains.user.entities.user import User
from app.domains.user.value_objects.user_role import UserRole
from app.shared.audit.models import AuditOperation, AuditRecord
from app.shared.audit.repositories.audit_operation_repository import (
    AuditOperationRepository,
)
from app.shared.audit.repositories.audit_repository import AuditRepository
from app.shared.unit_of_work.unit_of_work import UnitOfWork


class OrderApplicationService:
    """Coordinates Order use cases."""

    def __init__(
        self,
        repository: OrderRepository,
        customer_repository: CustomerRepository,
        device_repository: DeviceRepository,
        unit_of_work: UnitOfWork,
        audit_operation_repository: AuditOperationRepository,
        audit_repository: AuditRepository,
        event_dispatcher: object | None = None,
        instrument_type_repository: InstrumentTypeRepository | None = None,
    ) -> None:
        self._repository = repository
        self._customer_repository = customer_repository
        self._device_repository = device_repository
        self._uow = unit_of_work
        self._audit_operation_repository = audit_operation_repository
        self._audit_repository = audit_repository
        self._event_dispatcher = event_dispatcher
        self._instrument_type_repository = instrument_type_repository

    def create(self, command: CreateOrderCommand, user: User) -> Order:
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)

        customer = self._customer_repository.get(command.customer_id)
        if customer is None:
            raise CustomerNotFoundApplicationError

        with self._uow:
            order = Order.create(
                id=uuid4(),
                number=OrderNumber(command.number),
                customer_id=command.customer_id,
                received_at=datetime.now(UTC),
                planned_issue_at=command.planned_issue_at,
                comment=command.comment,
            )
            self._repository.save(order)

        return order

    def get(self, order_id: UUID) -> Order:
        """Get order."""
        order = self._repository.get(order_id)
        if order is None:
            raise OrderNotFoundApplicationError
        return order

    def list(self) -> list[Order]:
        """List orders."""
        return self._repository.list()

    def _ensure_instrument_serial_not_in_order(
        self,
        order: Order,
        instrument: Device,
        *,
        exclude_item_id: UUID | None = None,
    ) -> None:
        serial_number = instrument.serial_number.value.strip().casefold()
        for item in order.items:
            if item.instrument_id is None or item.id == exclude_item_id:
                continue
            existing = self._device_repository.get(item.instrument_id)
            if (
                existing is not None
                and existing.serial_number.value.strip().casefold() == serial_number
            ):
                raise InstrumentAlreadyInOrderApplicationError(
                    "СИ с таким заводским номером уже добавлено в этот заказ"
                )

    def add_item(self, command: AddOrderItemCommand, user: User) -> Order:
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)

        with self._uow:
            order = self.get(command.order_id)

            if command.instrument_id is not None:
                instrument = self._device_repository.get(command.instrument_id)
                if instrument is None or instrument.customer_id != order.customer_id:
                    raise InstrumentCustomerMismatchApplicationError(
                        "СИ не принадлежит заказчику заказа"
                    )

                self._ensure_instrument_serial_not_in_order(order, instrument)

            if (
                command.instrument_id is not None
                and self._repository.has_conflicting_order_for_instrument(
                    command.instrument_id,
                    exclude_order_id=order.id,
                )
            ):
                raise InstrumentAlreadyInActiveOrderApplicationError(
                    "СИ уже находится в другом активном заказе"
                )

            for _ in range(command.quantity):
                order.add_item(
                    OrderItem(
                        id=uuid4(),
                        instrument_id=command.instrument_id,
                        instrument_type_id=command.instrument_type_id,
                        quantity=1,
                        requested_operations=set(command.requested_operations),
                    )
                )
            self._repository.save(order)

        return order

    def update_item(
        self,
        command: UpdateOrderItemCommand,
        user: User,
    ) -> Order:
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)

        with self._uow:
            order = self.get(command.order_id)
            order.update_item(
                command.item_id,
                set(command.requested_operations),
            )
            self._repository.save(order)

        return order

    def assign_item_instrument(
        self,
        command: AssignOrderItemInstrumentCommand,
        user: User,
    ) -> Order:
        """Assign a concrete instrument to an order item."""
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)

        with self._uow:
            order = self.get(command.order_id)
            instrument = self._device_repository.get(command.instrument_id)

            if instrument is None or instrument.customer_id != order.customer_id:
                raise InstrumentCustomerMismatchApplicationError(
                    "СИ не принадлежит заказчику заказа"
                )

            self._ensure_instrument_serial_not_in_order(
                order,
                instrument,
                exclude_item_id=command.item_id,
            )

            if self._repository.has_conflicting_order_for_instrument(
                command.instrument_id,
                exclude_order_id=order.id,
            ):
                raise InstrumentAlreadyInActiveOrderApplicationError(
                    "СИ уже находится в другом активном заказе"
                )

            order.assign_instrument(
                command.item_id,
                command.instrument_id,
            )
            self._repository.save(order)

        return order

    def _get_composite_order_item(
        self, order: Order, item_id: UUID
    ) -> tuple[OrderItem, Device]:
        """Resolve an order item and its composite parent instrument."""
        item = next((value for value in order.items if value.id == item_id), None)
        if item is None:
            raise OrderException("Позиция заказа не найдена")
        if item.instrument_id is None:
            raise OrderException("Сначала назначьте СИ на позицию заказа")

        parent = self._device_repository.get(item.instrument_id)
        if parent is None or parent.customer_id != order.customer_id:
            raise InstrumentCustomerMismatchApplicationError(
                "СИ не принадлежит заказчику заказа"
            )
        if self._instrument_type_repository is None:
            raise OrderException("Справочник типов СИ недоступен")
        instrument_type = self._instrument_type_repository.get(
            parent.instrument_type_id
        )
        if instrument_type is None or not instrument_type.is_composite:
            raise OrderException("Состав можно задавать только для составного СИ")
        return item, parent

    def get_item_component_candidates(
        self,
        order_id: UUID,
        item_id: UUID,
        user: User,
    ) -> list[Device]:
        """Return instruments on the same site that can be selected as components."""
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)
        order = self.get(order_id)
        item, parent = self._get_composite_order_item(order, item_id)
        if parent.site_id is None:
            return []

        primary_instrument_ids = {
            value.instrument_id
            for value in order.items
            if value.instrument_id is not None and value.id != item.id
        }
        components_used_elsewhere = {
            component_id
            for value in order.items
            if value.id != item.id
            for component_id in value.component_instrument_ids
        }

        return [
            candidate
            for candidate in self._device_repository.list_by_site(
                parent.site_id,
                order.customer_id,
            )
            if candidate.id != parent.id
            and candidate.id not in primary_instrument_ids
            and candidate.id not in components_used_elsewhere
            and not self._repository.has_conflicting_order_for_instrument(
                candidate.id,
                exclude_order_id=order.id,
            )
        ]

    def set_item_components(
        self,
        order_id: UUID,
        item_id: UUID,
        instrument_ids: list[UUID],
        user: User,
    ) -> Order:
        """Save the selected component instruments as an order-position snapshot."""
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)
        with self._uow:
            order = self._repository.get_for_update(order_id)
            if order is None:
                raise OrderNotFoundApplicationError
            if order.status.value not in {"NEW", "REGISTERED"}:
                raise OrderException("Состав СИ нельзя менять после начала работ")

            item, parent = self._get_composite_order_item(order, item_id)
            if len(instrument_ids) != len(set(instrument_ids)):
                raise OrderException("Один датчик нельзя выбрать несколько раз")

            primary_instrument_ids = {
                value.instrument_id
                for value in order.items
                if value.instrument_id is not None and value.id != item.id
            }
            components_used_elsewhere = {
                component_id
                for value in order.items
                if value.id != item.id
                for component_id in value.component_instrument_ids
            }

            for instrument_id in instrument_ids:
                component = self._device_repository.get(instrument_id)
                if (
                    component is None
                    or component.customer_id != order.customer_id
                    or component.site_id != parent.site_id
                ):
                    raise OrderException(
                        "Все компоненты должны принадлежать тому же заказчику и узлу"
                    )
                if (
                    instrument_id == parent.id
                    or instrument_id in primary_instrument_ids
                ):
                    raise OrderException("Нельзя выбрать основное СИ как компонент")
                if instrument_id in components_used_elsewhere:
                    raise OrderException(
                        "Этот датчик уже включён в состав другой позиции заказа"
                    )
                if self._repository.has_conflicting_order_for_instrument(
                    instrument_id,
                    exclude_order_id=order.id,
                ):
                    raise InstrumentAlreadyInActiveOrderApplicationError(
                        "Датчик уже находится в другом активном заказе"
                    )

            item.set_component_instrument_ids(instrument_ids)
            self._repository.save(order)
        return order

    def delete_item(
        self,
        command: DeleteOrderItemCommand,
        user: User,
    ) -> Order:
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)

        with self._uow:
            order = self.get(command.order_id)
            order.remove_item(command.item_id)
            self._repository.save(order)

        return order

    def update(self, command: UpdateOrderCommand, user: User) -> Order:
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)
        with self._uow:
            order = self.get(command.order_id)
            order.update_details(
                planned_issue_at=command.planned_issue_at,
                comment=command.comment,
            )
            self._repository.save(order)
        return order

    def register(self, command: RegisterOrderCommand, user: User) -> Order:
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)
        operation_context = OperationContext(operation_id=uuid4(), actor_id=user.id)
        with self._uow:
            order = self.get(command.order_id)
            old_status = order.status.value
            order.register()
            self._uow.register_aggregate(order, operation_context.operation_id)
            self._repository.save(order)

            operation = AuditOperation(
                operation_id=operation_context.operation_id,
                initiated_by=user.id,
            )
            self._audit_operation_repository.save(operation)
            self._audit_repository.save(
                AuditRecord(
                    operation_id=operation_context.operation_id,
                    actor_id=user.id,
                    action="order.registered",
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
        return order
