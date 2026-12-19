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
from app.application.instrument_label.commands.issue_instrument_label_batch import (
    IssueInstrumentLabelBatchCommand,
)
from app.application.instrument_label.commands.request_instrument_label_print import (
    RequestInstrumentLabelPrintCommand,
)
from app.application.instrument_label.commands.replace_instrument_label import (
    ReplaceInstrumentLabelCommand,
)
from app.application.instrument_label.commands.void_instrument_label import (
    VoidInstrumentLabelCommand,
)
from app.application.instrument_label.exceptions import (
    InstrumentLabelCannotBePrintedApplicationError,
    InstrumentLabelCannotBeReplacedApplicationError,
    InstrumentLabelCannotBeVoidedApplicationError,
    InstrumentLabelCodeGenerationApplicationError,
    InstrumentLabelCustomerNotFoundApplicationError,
    InstrumentLabelNotAvailableApplicationError,
    InstrumentLabelNotFoundApplicationError,
    InstrumentLabelReasonRequiredApplicationError,
    InstrumentLabelValueAlreadyExistsApplicationError,
    InstrumentNotFoundForLabelApplicationError,
)
from app.application.instrument_label.services import (
    instrument_label_application_service as label_service,
)
from app.core.dependencies.services import get_instrument_label_service
from app.domains.user.entities.user import User
from app.schemas.instrument_label import (
    InstrumentLabelBatchIssue,
    InstrumentLabelBind,
    InstrumentLabelIssue,
    InstrumentLabelPrintRequest,
    InstrumentLabelRead,
    InstrumentLabelReplace,
    InstrumentLabelVoid,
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



@router.post(
    "/batch",
    response_model=list[InstrumentLabelRead],
    status_code=201,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def issue_label_batch(
    data: InstrumentLabelBatchIssue,
    user: User = Depends(get_current_user),
    service: label_service.InstrumentLabelApplicationService = Depends(
        get_instrument_label_service
    ),
):
    try:
        return service.issue_batch(
            IssueInstrumentLabelBatchCommand(count=data.count),
            user,
        )
    except InstrumentLabelCodeGenerationApplicationError:
        raise HTTPException(
            status_code=503,
            detail="Could not generate unique instrument label codes",
        ) from None



@router.post(
    "/print-request",
    response_model=list[InstrumentLabelRead],
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def request_label_print(
    data: InstrumentLabelPrintRequest,
    user: User = Depends(get_current_user),
    service: label_service.InstrumentLabelApplicationService = Depends(
        get_instrument_label_service
    ),
):
    try:
        return service.request_print(
            RequestInstrumentLabelPrintCommand(
                customer_id=data.customer_id,
                label_ids=data.label_ids,
            ),
            user,
        )
    except InstrumentLabelCustomerNotFoundApplicationError:
        raise HTTPException(status_code=404, detail="Customer not found") from None
    except InstrumentLabelNotFoundApplicationError:
        raise HTTPException(
            status_code=404,
            detail="Instrument label not found",
        ) from None
    except InstrumentLabelCannotBePrintedApplicationError:
        raise HTTPException(
            status_code=409,
            detail="Voided, replaced, or foreign-customer labels cannot be printed",
        ) from None
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from None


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


@router.post(
    "/{label_id}/replace",
    response_model=InstrumentLabelRead,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def replace_label(
    label_id: UUID,
    data: InstrumentLabelReplace,
    user: User = Depends(get_current_user),
    service: label_service.InstrumentLabelApplicationService = Depends(
        get_instrument_label_service
    ),
):
    try:
        return service.replace(
            ReplaceInstrumentLabelCommand(
                old_label_id=label_id,
                new_label_id=data.new_label_id,
                reason=data.reason,
            ),
            user,
        )
    except InstrumentLabelNotFoundApplicationError:
        raise HTTPException(
            status_code=404,
            detail="Instrument label not found",
        ) from None
    except InstrumentLabelCannotBeReplacedApplicationError:
        raise HTTPException(
            status_code=409,
            detail="Instrument label cannot be replaced",
        ) from None
    except InstrumentLabelNotAvailableApplicationError:
        raise HTTPException(
            status_code=409,
            detail="Replacement label is not available",
        ) from None
    except InstrumentLabelReasonRequiredApplicationError:
        raise HTTPException(
            status_code=422,
            detail="Replacement reason is required",
        ) from None


@router.post(
    "/{label_id}/void",
    response_model=InstrumentLabelRead,
    dependencies=[Depends(get_current_user), Depends(require_csrf)],
)
def void_label(
    label_id: UUID,
    data: InstrumentLabelVoid,
    user: User = Depends(get_current_user),
    service: label_service.InstrumentLabelApplicationService = Depends(
        get_instrument_label_service
    ),
):
    try:
        return service.void(
            VoidInstrumentLabelCommand(label_id=label_id, reason=data.reason),
            user,
        )
    except InstrumentLabelNotFoundApplicationError:
        raise HTTPException(
            status_code=404,
            detail="Instrument label not found",
        ) from None
    except InstrumentLabelCannotBeVoidedApplicationError:
        raise HTTPException(
            status_code=409,
            detail="Only an available label can be voided",
        ) from None
    except InstrumentLabelReasonRequiredApplicationError:
        raise HTTPException(
            status_code=422,
            detail="Void reason is required",
        ) from None
