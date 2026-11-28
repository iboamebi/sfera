from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.dependencies.auth import require_password_change_completed
from app.api.routers import instrument_type, organization, site
from app.api.routers.instrument_label import router as instrument_label_router
from app.api.routers.audit import router as audit_router
from app.api.routers.auth import router as auth_router
from app.api.routers.control_panel import router as control_panel_router
from app.api.routers.customer import router as customer_router
from app.api.routers.device import router as device_router
from app.api.routers.diagnostic import router as diagnostic_router
from app.api.routers.material import router as material_router
from app.api.routers.order import router as order_router
from app.api.routers.price_list import router as price_list_router
from app.api.routers.price_list_item import (
    router as price_list_item_router,
)
from app.api.routers.repair import router as repair_router
from app.api.routers.users import router as users_router
from app.api.routers.verification import router as verification_router
from app.api.routers.verification_actions import (
    router as verification_actions_router,
)
from app.api.routers.warehouse import router as warehouse_router
from app.api.routers.warehouse_movement import router as warehouse_movement_router
from app.api.routers.warehouse_stock import router as warehouse_stock_router
from app.api.routers.workflow import router as workflow_router
from app.application.authorization.authorization import AuthorizationError
from app.application.verification.exceptions import (
    VerificationNotFoundApplicationError,
)
from app.db import model_registry  # noqa: F401

app = FastAPI(title="Sphere")


@app.exception_handler(AuthorizationError)
def authorization_error_handler(
    request: Request,
    exc: AuthorizationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=403,
        content={"detail": str(exc)},
    )


@app.exception_handler(VerificationNotFoundApplicationError)
def verification_not_found_handler(
    request: Request,
    exc: VerificationNotFoundApplicationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)},
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://top.vlsfera.ru:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(
    control_panel_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    audit_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    organization.router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    site.router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    customer_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    order_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    verification_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    verification_actions_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    diagnostic_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    repair_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    material_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    warehouse_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    warehouse_stock_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    warehouse_movement_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    price_list_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    price_list_item_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    device_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    instrument_label_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    instrument_type.router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    workflow_router,
    dependencies=[Depends(require_password_change_completed)],
)
app.include_router(
    users_router,
    dependencies=[Depends(require_password_change_completed)],
)


@app.get("/health")
def health():
    return {"status": "ok"}
