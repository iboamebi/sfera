"""
Application service dependency providers.
"""

from datetime import timedelta

from fastapi import Depends

from app.application.audit.queries.audit_read_service import AuditReadService
from app.application.auth.services.authentication_application_service import (
    AuthenticationApplicationService,
)
from app.application.auth.services.change_password_application_service import (
    ChangePasswordApplicationService,
)
from app.application.auth.services.current_user_application_service import (
    CurrentUserApplicationService,
)
from app.application.auth.services.session_application_service import (
    SessionApplicationService,
)
from app.application.control_panel.queries.control_panel_overview_service import (
    ControlPanelOverviewService,
)
from app.application.customer.services.customer_application_service import (
    CustomerApplicationService,
)
from app.application.device.services.device_application_service import (
    DeviceApplicationService,
)
from app.application.device.services.device_site_assignment_application_service import (
    DeviceSiteAssignmentApplicationService,
)
from app.application.diagnostic.services.diagnostic_application_service import (
    DiagnosticApplicationService,
)
from app.application.instrument_label.services import (
    instrument_label_application_service as label_service,
)
from app.application.instrument_type.services import (
    instrument_type_application_service,
)
from app.application.material.services.material_application_service import (
    MaterialApplicationService,
)
from app.application.order.queries.order_read_service import (
    OrderReadService,
)
from app.application.order.services.order_application_service import (
    OrderApplicationService,
)
from app.application.order.services.order_readiness_application_service import (
    OrderReadinessApplicationService,
)
from app.application.organization.services.organization_application_service import (
    OrganizationApplicationService,
)
from app.application.price_list.services.price_list_application_service import (
    PriceListApplicationService,
)
from app.application.repair.services.repair_application_service import (
    RepairApplicationService,
)
from app.application.site.services.site_application_service import (
    SiteApplicationService,
)
from app.application.user.services.user_administration_application_service import (
    UserAdministrationApplicationService,
)
from app.application.verification.queries.verification_read_service import (
    VerificationReadService,
)
from app.application.verification.services.verification_application_service import (
    VerificationApplicationService,
)
from app.application.warehouse.queries.warehouse_movement_read_service import (
    WarehouseMovementReadService,
)
from app.application.warehouse.queries.warehouse_stock_read_service import (
    WarehouseStockReadService,
)
from app.application.warehouse.services.warehouse_application_service import (
    WarehouseApplicationService,
)
from app.application.workflow.services.workflow_application_service import (
    WorkflowApplicationService,
)
from app.core.config import settings
from app.core.dependencies.events import get_event_dispatcher
from app.core.dependencies.repositories import (
    get_audit_operation_repository,
    get_audit_read_repository,
    get_audit_repository,
    get_control_panel_read_repository,
    get_customer_repository,
    get_device_repository,
    get_diagnostic_repository,
    get_instrument_label_repository,
    get_instrument_type_repository,
    get_material_repository,
    get_order_read_repository,
    get_order_readiness_repository,
    get_order_repository,
    get_organization_repository,
    get_price_list_repository,
    get_repair_repository,
    get_session_repository,
    get_site_repository,
    get_user_repository,
    get_verification_read_repository,
    get_verification_repository,
    get_warehouse_movement_read_repository,
    get_warehouse_movement_repository,
    get_warehouse_repository,
    get_warehouse_stock_read_repository,
    get_warehouse_stock_repository,
    get_workflow_instance_repository,
    get_workflow_repository,
)
from app.core.dependencies.uow import get_unit_of_work
from app.domains.audit.repositories.audit_read_repository import AuditReadRepository
from app.domains.auth.repositories.session_repository import SessionRepository
from app.domains.control_panel.repositories.control_panel_read_repository import (
    ControlPanelReadRepository,
)
from app.domains.customer.repositories.customer_repository import CustomerRepository
from app.domains.device.repositories.device_repository import DeviceRepository
from app.domains.diagnostic.repositories.diagnostic_repository import (
    DiagnosticRepository,
)
from app.domains.instrument_label.repositories.instrument_label_repository import (
    InstrumentLabelRepository,
)
from app.domains.instrument_type.repositories.instrument_type_repository import (
    InstrumentTypeRepository,
)
from app.domains.material.repositories.material_repository import MaterialRepository
from app.domains.order.repositories.order_read_repository import (
    OrderReadRepository,
)
from app.domains.order.repositories.order_readiness_repository import (
    OrderReadinessRepository,
)
from app.domains.order.repositories.order_repository import OrderRepository
from app.domains.organization.repositories.organization_repository import (
    OrganizationRepository,
)
from app.domains.price_list.repositories.price_list_repository import (
    PriceListRepository,
)
from app.domains.repair.repositories.repair_repository import RepairRepository
from app.domains.site.repositories.site_repository import SiteRepository
from app.domains.user.repositories.user_repository import UserRepository
from app.domains.verification.repositories.verification_read_repository import (
    VerificationReadRepository,
)
from app.domains.verification.repositories.verification_repository import (
    VerificationRepository,
)
from app.domains.warehouse.repositories.warehouse_movement_read_repository import (
    WarehouseMovementReadRepository,
)
from app.domains.warehouse.repositories.warehouse_movement_repository import (
    WarehouseMovementRepository,
)
from app.domains.warehouse.repositories.warehouse_repository import WarehouseRepository
from app.domains.warehouse.repositories.warehouse_stock_read_repository import (
    WarehouseStockReadRepository,
)
from app.domains.warehouse.repositories.warehouse_stock_repository import (
    WarehouseStockRepository,
)
from app.domains.workflow.repositories.workflow_repository import (
    WorkflowInstanceRepository,
    WorkflowRepository,
)
from app.infrastructure.auth.password_hasher import Argon2PasswordHasher
from app.infrastructure.auth.session_token_generator import SecureSessionTokenGenerator
from app.shared.audit.repositories.audit_operation_repository import (
    AuditOperationRepository,
)
from app.shared.audit.repositories.audit_repository import AuditRepository
from app.shared.events.event_dispatcher import EventDispatcher
from app.shared.unit_of_work.unit_of_work import UnitOfWork


def get_password_hasher() -> Argon2PasswordHasher:
    """Provide password hasher implementation."""
    return Argon2PasswordHasher()


def get_authentication_service(
    repository: UserRepository = Depends(get_user_repository),
    password_hasher: Argon2PasswordHasher = Depends(get_password_hasher),
) -> AuthenticationApplicationService:
    """Provide Authentication application service."""
    return AuthenticationApplicationService(repository, password_hasher)


def get_change_password_service(
    repository: UserRepository = Depends(get_user_repository),
    password_hasher: Argon2PasswordHasher = Depends(get_password_hasher),
    uow: UnitOfWork = Depends(get_unit_of_work),
) -> ChangePasswordApplicationService:
    """Provide ChangePassword application service."""
    return ChangePasswordApplicationService(repository, password_hasher, uow)


def get_session_token_generator() -> SecureSessionTokenGenerator:
    """Provide secure authenticated session token generator."""
    return SecureSessionTokenGenerator()


def get_session_service(
    repository: SessionRepository = Depends(get_session_repository),
    token_generator: SecureSessionTokenGenerator = Depends(get_session_token_generator),
) -> SessionApplicationService:
    """Provide authenticated session application service."""
    return SessionApplicationService(
        repository,
        token_generator,
        ttl=timedelta(seconds=settings.AUTH_SESSION_TTL_SECONDS),
        inactivity_timeout=timedelta(
            seconds=settings.AUTH_SESSION_INACTIVITY_TIMEOUT_SECONDS
        ),
    )


def get_current_user_service(
    session_repository: SessionRepository = Depends(get_session_repository),
    user_repository: UserRepository = Depends(get_user_repository),
) -> CurrentUserApplicationService:
    """Provide CurrentUser application service."""
    return CurrentUserApplicationService(
        session_repository,
        user_repository,
        inactivity_timeout=timedelta(
            seconds=settings.AUTH_SESSION_INACTIVITY_TIMEOUT_SECONDS
        ),
    )


def get_user_administration_service(
    repository: UserRepository = Depends(get_user_repository),
    password_hasher: Argon2PasswordHasher = Depends(get_password_hasher),
    uow: UnitOfWork = Depends(get_unit_of_work),
    session_repository: SessionRepository = Depends(get_session_repository),
) -> UserAdministrationApplicationService:
    """Provide User administration application service."""
    return UserAdministrationApplicationService(
        repository,
        password_hasher,
        uow,
        session_repository,
    )


def get_order_service(
    repository: OrderRepository = Depends(get_order_repository),
    customer_repository: CustomerRepository = Depends(get_customer_repository),
    device_repository: DeviceRepository = Depends(get_device_repository),
    uow: UnitOfWork = Depends(get_unit_of_work),
    audit_operation_repository: AuditOperationRepository = Depends(
        get_audit_operation_repository,
    ),
    audit_repository: AuditRepository = Depends(get_audit_repository),
    event_dispatcher: EventDispatcher = Depends(get_event_dispatcher),
    instrument_type_repository: InstrumentTypeRepository = Depends(
        get_instrument_type_repository,
    ),
) -> OrderApplicationService:
    """Provide Order application service."""
    return OrderApplicationService(
        repository,
        customer_repository,
        device_repository,
        uow,
        audit_operation_repository,
        audit_repository,
        event_dispatcher,
        instrument_type_repository,
    )


def get_control_panel_overview_service(
    repository: ControlPanelReadRepository = Depends(
        get_control_panel_read_repository,
    ),
) -> ControlPanelOverviewService:
    """Provide the consolidated control-panel overview query service."""
    return ControlPanelOverviewService(repository)


def get_audit_read_service(
    repository: AuditReadRepository = Depends(get_audit_read_repository),
) -> AuditReadService:
    """Provide administrator audit read service."""
    return AuditReadService(repository)


def get_order_read_service(
    repository: OrderReadRepository = Depends(get_order_read_repository),
) -> OrderReadService:
    """Provide Order read service."""
    return OrderReadService(repository)


def get_order_readiness_service(
    order_repository: OrderRepository = Depends(get_order_repository),
    readiness_repository: OrderReadinessRepository = Depends(
        get_order_readiness_repository,
    ),
    uow: UnitOfWork = Depends(get_unit_of_work),
    audit_operation_repository: AuditOperationRepository = Depends(
        get_audit_operation_repository,
    ),
    audit_repository: AuditRepository = Depends(get_audit_repository),
) -> OrderReadinessApplicationService:
    """Provide order readiness evaluation and confirmation service."""
    return OrderReadinessApplicationService(
        order_repository,
        readiness_repository,
        uow,
        audit_operation_repository,
        audit_repository,
    )


def get_verification_read_service(
    repository: VerificationReadRepository = Depends(get_verification_read_repository),
) -> VerificationReadService:
    """Provide Verification read service."""
    return VerificationReadService(repository)


def get_verification_service(
    repository: VerificationRepository = Depends(get_verification_repository),
    order_repository: OrderRepository = Depends(get_order_repository),
    uow: UnitOfWork = Depends(get_unit_of_work),
    audit_operation_repository: AuditOperationRepository = Depends(
        get_audit_operation_repository,
    ),
    audit_repository: AuditRepository = Depends(get_audit_repository),
) -> VerificationApplicationService:
    """Provide Verification application service."""
    return VerificationApplicationService(
        repository,
        order_repository,
        uow,
        audit_operation_repository,
        audit_repository,
    )


def get_device_service(
    repository: DeviceRepository = Depends(get_device_repository),
    instrument_type_repository: InstrumentTypeRepository = Depends(
        get_instrument_type_repository
    ),
    customer_repository: CustomerRepository = Depends(get_customer_repository),
    site_repository: SiteRepository = Depends(get_site_repository),
    uow: UnitOfWork = Depends(get_unit_of_work),
) -> DeviceApplicationService:
    """Provide Device application service."""
    return DeviceApplicationService(
        repository,
        instrument_type_repository,
        customer_repository,
        site_repository,
        uow,
    )


def get_device_site_assignment_service(
    device_repository: DeviceRepository = Depends(get_device_repository),
    site_repository: SiteRepository = Depends(get_site_repository),
    uow: UnitOfWork = Depends(get_unit_of_work),
    audit_operation_repository: AuditOperationRepository = Depends(
        get_audit_operation_repository,
    ),
    audit_repository: AuditRepository = Depends(get_audit_repository),
) -> DeviceSiteAssignmentApplicationService:
    """Provide controlled Device Site assignment service."""
    return DeviceSiteAssignmentApplicationService(
        device_repository,
        site_repository,
        uow,
        audit_operation_repository,
        audit_repository,
    )


def get_instrument_label_service(
    repository: InstrumentLabelRepository = Depends(get_instrument_label_repository),
    device_repository: DeviceRepository = Depends(get_device_repository),
    customer_repository: CustomerRepository = Depends(get_customer_repository),
    uow: UnitOfWork = Depends(get_unit_of_work),
    audit_operation_repository: AuditOperationRepository = Depends(
        get_audit_operation_repository,
    ),
    audit_repository: AuditRepository = Depends(get_audit_repository),
) -> label_service.InstrumentLabelApplicationService:
    """Provide InstrumentLabel application service."""
    return label_service.InstrumentLabelApplicationService(
        repository,
        device_repository,
        customer_repository,
        uow,
        audit_operation_repository,
        audit_repository,
    )


def get_instrument_type_service(
    repository: InstrumentTypeRepository = Depends(get_instrument_type_repository),
    uow: UnitOfWork = Depends(get_unit_of_work),
) -> instrument_type_application_service.InstrumentTypeApplicationService:
    """Provide InstrumentType application service."""
    return instrument_type_application_service.InstrumentTypeApplicationService(
        repository,
        uow,
    )


def get_customer_service(
    repository: CustomerRepository = Depends(get_customer_repository),
    uow: UnitOfWork = Depends(get_unit_of_work),
) -> CustomerApplicationService:
    """Provide Customer application service."""
    return CustomerApplicationService(repository, uow)


def get_material_service(
    repository: MaterialRepository = Depends(get_material_repository),
) -> MaterialApplicationService:
    """Provide Material application service."""
    return MaterialApplicationService(repository)


def get_warehouse_service(
    warehouse_repository: WarehouseRepository = Depends(get_warehouse_repository),
    stock_repository: WarehouseStockRepository = Depends(
        get_warehouse_stock_repository
    ),
    movement_repository: WarehouseMovementRepository = Depends(
        get_warehouse_movement_repository
    ),
    uow: UnitOfWork = Depends(get_unit_of_work),
) -> WarehouseApplicationService:
    """Provide Warehouse application service."""
    return WarehouseApplicationService(
        warehouse_repository,
        stock_repository,
        movement_repository,
        uow,
    )


def get_warehouse_stock_read_service(
    repository: WarehouseStockReadRepository = Depends(
        get_warehouse_stock_read_repository,
    ),
) -> WarehouseStockReadService:
    return WarehouseStockReadService(repository)


def get_warehouse_movement_read_service(
    repository: WarehouseMovementReadRepository = Depends(
        get_warehouse_movement_read_repository,
    ),
) -> WarehouseMovementReadService:
    """Provide warehouse movement history query service."""
    return WarehouseMovementReadService(repository)


def get_organization_service(
    repository: OrganizationRepository = Depends(get_organization_repository),
    uow: UnitOfWork = Depends(get_unit_of_work),
) -> OrganizationApplicationService:
    """Provide Organization application service."""
    return OrganizationApplicationService(repository, uow)


def get_site_service(
    repository: SiteRepository = Depends(get_site_repository),
    customer_repository: CustomerRepository = Depends(get_customer_repository),
    uow: UnitOfWork = Depends(get_unit_of_work),
) -> SiteApplicationService:
    """Provide Site application service."""
    return SiteApplicationService(repository, customer_repository, uow)


def get_workflow_service(
    repository: WorkflowRepository = Depends(get_workflow_repository),
    instance_repository: WorkflowInstanceRepository = Depends(
        get_workflow_instance_repository
    ),
) -> WorkflowApplicationService:
    """Provide Workflow application service."""
    return WorkflowApplicationService(repository, instance_repository)


def get_price_list_service(
    repository: PriceListRepository = Depends(get_price_list_repository),
) -> PriceListApplicationService:
    """Provide PriceList application service."""
    return PriceListApplicationService(repository)


def get_repair_service(
    repository: RepairRepository = Depends(get_repair_repository),
    order_repository: OrderRepository = Depends(get_order_repository),
    uow: UnitOfWork = Depends(get_unit_of_work),
    audit_operation_repository: AuditOperationRepository = Depends(
        get_audit_operation_repository,
    ),
    audit_repository: AuditRepository = Depends(get_audit_repository),
) -> RepairApplicationService:
    """Provide Repair application service."""
    return RepairApplicationService(
        repository,
        uow,
        audit_operation_repository,
        audit_repository,
        order_repository,
    )


def get_diagnostic_service(
    repository: DiagnosticRepository = Depends(get_diagnostic_repository),
    order_repository: OrderRepository = Depends(get_order_repository),
    uow: UnitOfWork = Depends(get_unit_of_work),
    audit_operation_repository: AuditOperationRepository = Depends(
        get_audit_operation_repository,
    ),
    audit_repository: AuditRepository = Depends(get_audit_repository),
) -> DiagnosticApplicationService:
    """Provide Diagnostic application service."""
    return DiagnosticApplicationService(
        repository,
        uow,
        audit_operation_repository,
        audit_repository,
        order_repository,
    )
