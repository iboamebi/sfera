"""Instrument label API."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies.auth import get_current_user
from app.api.security.csrf import require_csrf
from app.application.instrument_label.commands.bind_instrument_label import (
    BindInstrumentLabelCommand,
)
from app.application.instrument_label.commands.issue_instrument_label import (
    IssueInstrumentLabelCommand,
)
from app.application.instrument_label.exceptions import (
    InstrumentLabelNotAvailableApplicationError,
    InstrumentLabelNotFoundApplicationError,
    InstrumentLabelValueAlreadyExistsApplicationError,
    InstrumentNotFoundForLabelApplicationError,
)
from app.application.instrument_label.services import (
    instrument_label_application_service as label_service,
)
from app.core.dependencies.services import get_instrument_label_service
from app.domains.user.entities.user import User
from app.schemas.instrument_label import (
    InstrumentLabelBind,
    InstrumentLabelIssue,
    InstrumentLabelRead,
)

router = APIRouter(prefix="/instrument-labels", tags=["Instrument Labels"])


@router.post(
    "/",
    response_model=InstrumentLabelRead,
    status_code=201,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def issue_label(
    data: InstrumentLabelIssue,
    user: User = Depends(get_current_user),
    service: label_service.InstrumentLabelApplicationService = Depends(
        get_instrument_label_service
    ),
):
    try:
        return service.issue(
            IssueInstrumentLabelCommand(
                value=data.value,
                label_type=data.label_type,
            ),
            user,
        )
    except InstrumentLabelValueAlreadyExistsApplicationError:
        raise HTTPException(
            status_code=409,
            detail="Instrument label value already exists",
        ) from None


@router.get(
    "/by-value/{value}",
    response_model=InstrumentLabelRead,
)
def get_label_by_value(
    value: str,
    service: label_service.InstrumentLabelApplicationService = Depends(
        get_instrument_label_service
    ),
):
    try:
        return service.get_by_value(value)
    except InstrumentLabelNotFoundApplicationError:
        raise HTTPException(
            status_code=404,
            detail="Instrument label not found",
        ) from None


@router.post(
    "/{label_id}/bind",
    response_model=InstrumentLabelRead,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def bind_label(
    label_id: UUID,
    data: InstrumentLabelBind,
    user: User = Depends(get_current_user),
    service: label_service.InstrumentLabelApplicationService = Depends(
        get_instrument_label_service
    ),
):
    try:
        return service.bind(
            BindInstrumentLabelCommand(
                label_id=label_id,
                instrument_id=data.instrument_id,
            ),
            user,
        )
    except InstrumentLabelNotFoundApplicationError:
        raise HTTPException(
            status_code=404,
            detail="Instrument label not found",
        ) from None
    except InstrumentNotFoundForLabelApplicationError:
        raise HTTPException(
            status_code=404,
            detail="Instrument not found",
        ) from None
    except InstrumentLabelNotAvailableApplicationError:
        raise HTTPException(
            status_code=409,
            detail="Instrument label is not available",
        ) from None
