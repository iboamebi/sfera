"""Diagnostic API router."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies.auth import get_current_user
from app.api.security.csrf import require_csrf
from app.application.diagnostic.commands.complete_diagnostic import (
    CompleteDiagnosticCommand,
)
from app.application.diagnostic.commands.create_diagnostic import (
    CreateDiagnosticCommand,
)
from app.application.diagnostic.commands.set_recommendation import (
    SetRecommendationCommand,
)
from app.application.diagnostic.exceptions import (
    DiagnosticNotFoundApplicationError,
)
from app.application.diagnostic.services.diagnostic_application_service import (
    DiagnosticApplicationService,
)
from app.application.order.exceptions import (
    OrderCannotAcceptNewWorkApplicationError,
    OrderNotFoundApplicationError,
)
from app.core.dependencies.services import get_diagnostic_service
from app.domains.user.entities.user import User
from app.schemas.diagnostic import (
    DiagnosticConclusion,
    DiagnosticCreate,
    DiagnosticRead,
    DiagnosticRecommendation,
)

router = APIRouter(
    prefix="/diagnostics",
    tags=["Diagnostics"],
)


@router.get(
    "/{diagnostic_id}",
    response_model=DiagnosticRead,
)
def get_diagnostic(
    diagnostic_id: UUID,
    service: DiagnosticApplicationService = Depends(
        get_diagnostic_service,
    ),
):
    try:
        return service.get(
            diagnostic_id,
        )

    except DiagnosticNotFoundApplicationError:
        raise HTTPException(
            status_code=404,
            detail="Diagnostic not found",
        ) from None


@router.post(
    "",
    response_model=DiagnosticRead,
    dependencies=[Depends(require_csrf)],
)
def create_diagnostic(
    data: DiagnosticCreate,
    user: User = Depends(get_current_user),
    service: DiagnosticApplicationService = Depends(
        get_diagnostic_service,
    ),
):
    try:
        return service.create(
            CreateDiagnosticCommand(
                order_item_id=data.order_item_id,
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
    "/{diagnostic_id}/conclusion",
    response_model=DiagnosticRead,
    dependencies=[Depends(require_csrf)],
)
def complete_diagnostic(
    diagnostic_id: UUID,
    data: DiagnosticConclusion,
    user: User = Depends(get_current_user),
    service: DiagnosticApplicationService = Depends(
        get_diagnostic_service,
    ),
):
    return service.complete(
        CompleteDiagnosticCommand(
            diagnostic_id=diagnostic_id,
            conclusion=data.conclusion,
        ),
        user,
    )


@router.post(
    "/{diagnostic_id}/recommendation",
    response_model=DiagnosticRead,
    dependencies=[Depends(require_csrf)],
)
def set_recommendation(
    diagnostic_id: UUID,
    data: DiagnosticRecommendation,
    user: User = Depends(get_current_user),
    service: DiagnosticApplicationService = Depends(
        get_diagnostic_service,
    ),
):
    return service.set_recommendation(
        SetRecommendationCommand(
            diagnostic_id=diagnostic_id,
            recommendation=data.recommendation,
        ),
        user,
    )
