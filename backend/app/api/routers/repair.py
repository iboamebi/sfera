"""Repair API router."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies.auth import get_current_user
from app.api.security.csrf import require_csrf
from app.application.order.exceptions import (
    OrderCannotAcceptNewWorkApplicationError,
    OrderNotFoundApplicationError,
)
from app.application.repair.commands.create_repair import (
    CreateRepairCommand,
)
from app.application.repair.exceptions import (
    RepairNotFoundApplicationError,
)
from app.application.repair.services.repair_application_service import (
    RepairApplicationService,
)
from app.core.dependencies.services import get_repair_service
from app.domains.user.entities.user import User
from app.schemas.repair import (
    RepairComplete,
    RepairCreate,
    RepairRead,
)

router = APIRouter(
    prefix="/repairs",
    tags=["Repairs"],
)


@router.get(
    "/{repair_id}",
    response_model=RepairRead,
)
def get_repair(
    repair_id: UUID,
    service: RepairApplicationService = Depends(
        get_repair_service,
    ),
):
    try:
        return service.get(
            repair_id,
        )

    except RepairNotFoundApplicationError:
        raise HTTPException(
            status_code=404,
            detail="Repair not found",
        ) from None


@router.post(
    "",
    response_model=RepairRead,
    dependencies=[Depends(require_csrf)],
)
def create_repair(
    data: RepairCreate,
    user: User = Depends(get_current_user),
    service: RepairApplicationService = Depends(
        get_repair_service,
    ),
):
    try:
        return service.create(
            CreateRepairCommand(
                order_item_id=data.order_item_id,
                description=data.description,
            ),
            user,
        )
    except OrderNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Order item not found") from None
    except OrderCannotAcceptNewWorkApplicationError:
        raise HTTPException(
            status_code=409, detail="Order status does not allow work to start"
        ) from None


@router.post(
    "/{repair_id}/start",
    response_model=RepairRead,
    dependencies=[Depends(require_csrf)],
)
def start_repair(
    repair_id: UUID,
    user: User = Depends(get_current_user),
    service: RepairApplicationService = Depends(
        get_repair_service,
    ),
):
    try:
        return service.start(repair_id, user)
    except RepairNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Repair not found") from None
    except OrderNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Order item not found") from None
    except OrderCannotAcceptNewWorkApplicationError:
        raise HTTPException(
            status_code=409, detail="Order status does not allow work to start"
        ) from None


@router.post(
    "/{repair_id}/complete",
    response_model=RepairRead,
    dependencies=[Depends(require_csrf)],
)
def complete_repair(
    repair_id: UUID,
    data: RepairComplete,
    user: User = Depends(get_current_user),
    service: RepairApplicationService = Depends(
        get_repair_service,
    ),
):
    return service.complete(
        repair_id,
        data.result,
        user,
    )


@router.post(
    "/{repair_id}/cancel",
    response_model=RepairRead,
    dependencies=[Depends(require_csrf)],
)
def cancel_repair(
    repair_id: UUID,
    user: User = Depends(get_current_user),
    service: RepairApplicationService = Depends(
        get_repair_service,
    ),
):
    return service.cancel(
        repair_id,
        user,
    )
