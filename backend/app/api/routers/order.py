"""Order API router."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.api.dependencies.auth import get_current_user
from app.api.security.csrf import require_csrf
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
from app.application.order.queries.order_read_service import OrderReadService
from app.application.order.services.order_application_service import (
    OrderApplicationService,
)
from app.application.order.services.order_readiness_application_service import (
    OrderReadinessApplicationService,
    OrderReadinessBlockedApplicationError,
)
from app.core.dependencies.services import (
    get_order_read_service,
    get_order_readiness_service,
    get_order_service,
)
from app.domains.order.exceptions.order_exception import OrderException
from app.domains.order.value_objects.order_item_operation import OrderItemOperation
from app.domains.user.entities.user import User
from app.schemas.order import (
    OrderCreate,
    OrderRead,
    OrderReadinessRead,
    OrderUpdate,
)

router = APIRouter(prefix="/orders", tags=["Orders"])


class OrderItemCreate(BaseModel):
    """Request schema for adding an order item."""

    instrument_id: UUID | None = None
    instrument_type_id: UUID | None = None
    quantity: int = Field(default=1, ge=1)
    requested_operations: set[OrderItemOperation] = Field(default_factory=set)


class OrderItemUpdate(BaseModel):
    """Request schema for updating an order item."""

    requested_operations: set[OrderItemOperation] = Field(default_factory=set)


class OrderItemComponentsUpdate(BaseModel):
    """Request schema for replacing an order item component selection."""

    instrument_ids: list[UUID] = Field(default_factory=list)


class CompositeComponentCandidateRead(BaseModel):
    """Instrument available for selection as a composite component."""

    id: UUID
    name: str | None = None
    serial_number: str
    instrument_type_id: UUID


class OrderItemInstrumentAssign(BaseModel):
    """Request schema for assigning a concrete instrument to an order item."""

    instrument_id: UUID


@router.post(
    "/",
    response_model=OrderRead,
    status_code=201,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def create_order(
    data: OrderCreate,
    user: User = Depends(get_current_user),
    service: OrderApplicationService = Depends(get_order_service),
    read_service: OrderReadService = Depends(get_order_read_service),
):
    order = service.create(
        CreateOrderCommand(
            customer_id=data.customer_id,
            number=data.number,
            planned_issue_at=data.planned_issue_at,
            comment=data.comment,
        ),
        user,
    )

    read_order = read_service.get(order.id)
    if read_order is None:
        raise HTTPException(status_code=500, detail="Created order could not be loaded")

    return read_order


@router.get("/", response_model=list[OrderRead])
def list_orders(service: OrderReadService = Depends(get_order_read_service)):
    return service.list()


@router.post(
    "/{order_id}/items",
    response_model=OrderRead,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def add_order_item(
    order_id: UUID,
    data: OrderItemCreate,
    user: User = Depends(get_current_user),
    service: OrderApplicationService = Depends(get_order_service),
    read_service: OrderReadService = Depends(get_order_read_service),
):
    try:
        service.add_item(
            AddOrderItemCommand(
                order_id=order_id,
                instrument_id=data.instrument_id,
                instrument_type_id=data.instrument_type_id,
                quantity=data.quantity,
                requested_operations=frozenset(data.requested_operations),
            ),
            user,
        )

        order = read_service.get(order_id)
        if order is None:
            raise HTTPException(
                status_code=500,
                detail="Added order item order could not be loaded",
            )

        return order
    except OrderNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Order not found") from None
    except InstrumentAlreadyInActiveOrderApplicationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    except InstrumentAlreadyInOrderApplicationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    except InstrumentCustomerMismatchApplicationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    except OrderException as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None


@router.patch(
    "/{order_id}/items/{item_id}",
    response_model=OrderRead,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def update_order_item(
    order_id: UUID,
    item_id: UUID,
    data: OrderItemUpdate,
    user: User = Depends(get_current_user),
    service: OrderApplicationService = Depends(get_order_service),
    read_service: OrderReadService = Depends(get_order_read_service),
):
    try:
        service.update_item(
            UpdateOrderItemCommand(
                order_id=order_id,
                item_id=item_id,
                requested_operations=frozenset(data.requested_operations),
            ),
            user,
        )

        order = read_service.get(order_id)
        if order is None:
            raise HTTPException(
                status_code=500,
                detail="Updated order item order could not be loaded",
            )

        return order
    except OrderNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Order not found") from None
    except OrderException as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None


@router.patch(
    "/{order_id}/items/{item_id}/instrument",
    response_model=OrderRead,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def assign_order_item_instrument(
    order_id: UUID,
    item_id: UUID,
    data: OrderItemInstrumentAssign,
    user: User = Depends(get_current_user),
    service: OrderApplicationService = Depends(get_order_service),
    read_service: OrderReadService = Depends(get_order_read_service),
):
    try:
        service.assign_item_instrument(
            AssignOrderItemInstrumentCommand(
                order_id=order_id,
                item_id=item_id,
                instrument_id=data.instrument_id,
            ),
            user,
        )

        order = read_service.get(order_id)
        if order is None:
            raise HTTPException(
                status_code=500,
                detail="Assigned order item instrument order could not be loaded",
            )

        return order
    except OrderNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Order not found") from None
    except InstrumentAlreadyInActiveOrderApplicationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    except InstrumentAlreadyInOrderApplicationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    except InstrumentCustomerMismatchApplicationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    except OrderException as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None


@router.delete(
    "/{order_id}/items/{item_id}",
    response_model=OrderRead,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def delete_order_item(
    order_id: UUID,
    item_id: UUID,
    user: User = Depends(get_current_user),
    service: OrderApplicationService = Depends(get_order_service),
    read_service: OrderReadService = Depends(get_order_read_service),
):
    try:
        service.delete_item(
            DeleteOrderItemCommand(order_id=order_id, item_id=item_id),
            user,
        )

        order = read_service.get(order_id)
        if order is None:
            raise HTTPException(
                status_code=500,
                detail="Deleted order item order could not be loaded",
            )

        return order
    except OrderNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Order not found") from None
    except OrderException as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None


@router.patch(
    "/{order_id}",
    response_model=OrderRead,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def update_order(
    order_id: UUID,
    data: OrderUpdate,
    user: User = Depends(get_current_user),
    service: OrderApplicationService = Depends(get_order_service),
    read_service: OrderReadService = Depends(get_order_read_service),
):
    try:
        service.update(
            UpdateOrderCommand(
                order_id=order_id,
                planned_issue_at=data.planned_issue_at,
                comment=data.comment,
            ),
            user,
        )
        order = read_service.get(order_id)
        if order is None:
            raise HTTPException(
                status_code=500,
                detail="Updated order could not be loaded",
            )
        return order
    except OrderNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Order not found") from None


@router.post(
    "/{order_id}/register",
    response_model=OrderRead,
    dependencies=[Depends(require_csrf)],
)
def register_order(
    order_id: UUID,
    user: User = Depends(get_current_user),
    service: OrderApplicationService = Depends(get_order_service),
    read_service: OrderReadService = Depends(get_order_read_service),
):
    service.register(RegisterOrderCommand(order_id=order_id), user)

    order = read_service.get(order_id)
    if order is None:
        raise HTTPException(
            status_code=500,
            detail="Registered order could not be loaded",
        )

    return order


@router.get("/{order_id}", response_model=OrderRead)
def get_order(
    order_id: UUID,
    service: OrderReadService = Depends(get_order_read_service),
):
    order = service.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.get(
    "/{order_id}/readiness",
    response_model=OrderReadinessRead,
)
def get_order_readiness(
    order_id: UUID,
    service: OrderReadinessApplicationService = Depends(
        get_order_readiness_service,
    ),
):
    """Return whether all requested operations allow readiness confirmation."""
    try:
        readiness = service.get(order_id)
    except OrderNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Order not found") from None
    return OrderReadinessRead(
        order_id=readiness.order_id,
        can_confirm=readiness.can_confirm,
        blockers=list(readiness.blockers),
    )


@router.post(
    "/{order_id}/confirm-readiness",
    response_model=OrderRead,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def confirm_order_readiness(
    order_id: UUID,
    user: User = Depends(get_current_user),
    service: OrderReadinessApplicationService = Depends(
        get_order_readiness_service,
    ),
    read_service: OrderReadService = Depends(get_order_read_service),
):
    """Confirm that the order is ready for physical issue."""
    try:
        service.confirm(order_id, user)
    except OrderNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Order not found") from None
    except OrderReadinessBlockedApplicationError as exc:
        raise HTTPException(
            status_code=409,
            detail={"message": str(exc), "blockers": list(exc.blockers)},
        ) from None

    order = read_service.get(order_id)
    if order is None:
        raise HTTPException(
            status_code=500,
            detail="Confirmed order could not be loaded",
        )
    return order


@router.get(
    "/{order_id}/items/{item_id}/component-candidates",
    response_model=list[CompositeComponentCandidateRead],
)
def get_order_item_component_candidates(
    order_id: UUID,
    item_id: UUID,
    user: User = Depends(get_current_user),
    service: OrderApplicationService = Depends(get_order_service),
):
    """List instruments from the same site that can be selected as components."""
    try:
        candidates = service.get_item_component_candidates(order_id, item_id, user)
    except OrderNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Order not found") from None
    except InstrumentCustomerMismatchApplicationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    except OrderException as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None

    return [
        CompositeComponentCandidateRead(
            id=device.id,
            name=device.name,
            serial_number=device.serial_number.value,
            instrument_type_id=device.instrument_type_id,
        )
        for device in candidates
    ]


@router.put(
    "/{order_id}/items/{item_id}/components",
    response_model=OrderRead,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def update_order_item_components(
    order_id: UUID,
    item_id: UUID,
    data: OrderItemComponentsUpdate,
    user: User = Depends(get_current_user),
    service: OrderApplicationService = Depends(get_order_service),
    read_service: OrderReadService = Depends(get_order_read_service),
):
    """Replace the component snapshot of a composite order item."""
    try:
        service.set_item_components(order_id, item_id, data.instrument_ids, user)
    except OrderNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Order not found") from None
    except InstrumentAlreadyInActiveOrderApplicationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    except InstrumentCustomerMismatchApplicationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from None
    except OrderException as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None

    order = read_service.get(order_id)
    if order is None:
        raise HTTPException(status_code=500, detail="Updated order could not be loaded")
    return order
