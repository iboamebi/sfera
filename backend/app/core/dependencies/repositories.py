"""Repository dependency providers."""

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.dependencies.database import get_session
from app.domains.audit.repositories.audit_read_repository import AuditReadRepository
from app.domains.auth.repositories.session_repository import SessionRepository
from app.domains.control_panel.repositories.control_panel_read_repository import (
    ControlPanelReadRepository,
)
from app.domains.customer.repositories.customer_repository import (
    CustomerRepository,
)
from app.domains.device.repositories.device_repository import (
    DeviceRepository,
)
from app.domains.diagnostic.repositories.diagnostic_repository import (
    DiagnosticRepository,
)
from app.domains.instrument_label.repositories.instrument_label_repository import (
    InstrumentLabelRepository,
)
from app.domains.instrument_type.repositories.instrument_type_repository import (
    InstrumentTypeRepository,
)
from app.domains.material.repositories.material_repository import (
    MaterialRepository,
)
from app.domains.order.repositories.order_read_repository import (
    OrderReadRepository,
)
from app.domains.order.repositories.order_readiness_repository import (
    OrderReadinessRepository,
)
from app.domains.order.repositories.order_repository import (
    OrderRepository,
)
from app.domains.organization.repositories.organization_repository import (
    OrganizationRepository,
)
from app.domains.price_list.repositories.price_list_repository import (
    PriceListRepository,
)
from app.domains.repair.repositories.repair_repository import (
    RepairRepository,
)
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
from app.domains.warehouse.repositories.warehouse_repository import (
    WarehouseRepository,
)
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
from app.infrastructure.audit.audit_operation_repository import (
    AuditOperationRepositorySQLAlchemy,
)
from app.infrastructure.audit.audit_read_repository import (
    AuditReadRepositorySQLAlchemy,
)
from app.infrastructure.audit.audit_repository import AuditRepositorySQLAlchemy
from app.infrastructure.auth.session_repository import (
    SessionRepositorySQLAlchemy,
)
from app.infrastructure.control_panel.control_panel_read_repository import (
    ControlPanelReadRepositorySQLAlchemy,
)
from app.infrastructure.customer.customer_repository import (
    CustomerRepositorySQLAlchemy,
)
from app.infrastructure.device.device_repository import (
    DeviceRepositorySQLAlchemy,
)
from app.infrastructure.diagnostic.diagnostic_repository import (
    DiagnosticRepositorySQLAlchemy,
)
from app.infrastructure.instrument_label.instrument_label_repository import (
    InstrumentLabelRepositorySQLAlchemy,
)
from app.infrastructure.instrument_type.instrument_type_repository import (
    InstrumentTypeRepositorySQLAlchemy,
)
from app.infrastructure.integration.integration_log_repository import (
    IntegrationLogRepositorySQLAlchemy,
)
from app.infrastructure.material.material_repository import (
    MaterialRepositorySQLAlchemy,
)
from app.infrastructure.order.order_read_repository import (
    OrderReadRepositorySQLAlchemy,
)
from app.infrastructure.order.order_readiness_repository import (
    OrderReadinessRepositorySQLAlchemy,
)
from app.infrastructure.order.order_repository import (
    OrderRepositorySQLAlchemy,
)
from app.infrastructure.organization.organization_repository import (
    OrganizationRepositorySQLAlchemy,
)
from app.infrastructure.price_list.price_list_repository import (
    PriceListRepositorySQLAlchemy,
)
from app.infrastructure.repair.repair_repository import (
    RepairRepositorySQLAlchemy,
)
from app.infrastructure.site.site_repository import SiteRepositorySQLAlchemy
from app.infrastructure.user.user_repository import UserRepositorySQLAlchemy
from app.infrastructure.verification.verification_read_repository import (
    VerificationReadRepositorySQLAlchemy,
)
from app.infrastructure.verification.verification_repository import (
    VerificationRepositorySQLAlchemy,
)
from app.infrastructure.warehouse.warehouse_movement_read_repository import (
    WarehouseMovementReadRepositorySQLAlchemy,
)
from app.infrastructure.warehouse.warehouse_movement_repository import (
    WarehouseMovementRepositorySQLAlchemy,
)
from app.infrastructure.warehouse.warehouse_repository import (
    WarehouseRepositorySQLAlchemy,
)
from app.infrastructure.warehouse.warehouse_stock_read_repository import (
    WarehouseStockReadRepositorySQLAlchemy,
)
from app.infrastructure.warehouse.warehouse_stock_repository import (
    WarehouseStockRepositorySQLAlchemy,
)
from app.infrastructure.workflow.workflow_instance_repository import (
    WorkflowInstanceRepositorySQLAlchemy,
)
from app.infrastructure.workflow.workflow_repository import WorkflowRepositorySQLAlchemy
from app.shared.audit.repositories.audit_operation_repository import (
    AuditOperationRepository,
)
from app.shared.audit.repositories.audit_repository import AuditRepository
from app.shared.integration.repositories.integration_log_repository import (
    IntegrationLogRepository,
)


def get_control_panel_read_repository(
    session: Session = Depends(get_session),
) -> ControlPanelReadRepository:
    """Provide the consolidated control-panel read repository."""
    return ControlPanelReadRepositorySQLAlchemy(session)


def get_audit_read_repository(
    session: Session = Depends(get_session),
) -> AuditReadRepository:
    """Provide read-only Audit repository."""

    return AuditReadRepositorySQLAlchemy(session)


def get_audit_repository(
    session: Session = Depends(get_session),
) -> AuditRepository:
    """Provide Audit repository."""

    return AuditRepositorySQLAlchemy(session)


def get_audit_operation_repository(
    session: Session = Depends(get_session),
) -> AuditOperationRepository:
    """Provide Audit operation repository."""

    return AuditOperationRepositorySQLAlchemy(session)


def get_material_repository(
    session: Session = Depends(get_session),
) -> MaterialRepository:
    """Provide Material repository."""

    return MaterialRepositorySQLAlchemy(session)


def get_diagnostic_repository(
    session: Session = Depends(get_session),
) -> DiagnosticRepository:
    """Provide Diagnostic repository."""

    return DiagnosticRepositorySQLAlchemy(session)


def get_warehouse_repository(
    session: Session = Depends(get_session),
) -> WarehouseRepository:
    """Provide Warehouse repository."""

    return WarehouseRepositorySQLAlchemy(session)


def get_warehouse_stock_repository(
    session: Session = Depends(get_session),
) -> WarehouseStockRepository:
    """Provide WarehouseStock repository."""

    return WarehouseStockRepositorySQLAlchemy(session)


def get_warehouse_stock_read_repository(
    session: Session = Depends(get_session),
) -> WarehouseStockReadRepository:
    return WarehouseStockReadRepositorySQLAlchemy(session)


def get_warehouse_movement_repository(
    session: Session = Depends(get_session),
) -> WarehouseMovementRepository:
    """Provide WarehouseMovement repository."""

    return WarehouseMovementRepositorySQLAlchemy(session)


def get_warehouse_movement_read_repository(
    session: Session = Depends(get_session),
) -> WarehouseMovementReadRepository:
    """Provide read-only WarehouseMovement repository."""

    return WarehouseMovementReadRepositorySQLAlchemy(session)


def get_organization_repository(
    session: Session = Depends(get_session),
) -> OrganizationRepository:
    """Provide Organization repository."""

    return OrganizationRepositorySQLAlchemy(session)


def get_customer_repository(
    session: Session = Depends(get_session),
) -> CustomerRepository:
    """Provide Customer repository."""

    return CustomerRepositorySQLAlchemy(session)


def get_device_repository(
    session: Session = Depends(get_session),
) -> DeviceRepository:
    """Provide Device repository."""

    return DeviceRepositorySQLAlchemy(session)


def get_instrument_label_repository(
    session: Session = Depends(get_session),
) -> InstrumentLabelRepository:
    """Provide InstrumentLabel repository."""
    return InstrumentLabelRepositorySQLAlchemy(session)


def get_instrument_type_repository(
    session: Session = Depends(get_session),
) -> InstrumentTypeRepository:
    """Provide InstrumentType repository."""

    return InstrumentTypeRepositorySQLAlchemy(session)


def get_order_repository(
    session: Session = Depends(get_session),
) -> OrderRepository:
    """Provide Order repository."""

    return OrderRepositorySQLAlchemy(session)


def get_order_readiness_repository(
    session: Session = Depends(get_session),
) -> OrderReadinessRepository:
    """Provide order operation readiness repository."""
    return OrderReadinessRepositorySQLAlchemy(session)


def get_order_read_repository(
    session: Session = Depends(get_session),
) -> OrderReadRepository:
    """Provide Order read repository."""

    return OrderReadRepositorySQLAlchemy(session)


def get_verification_read_repository(
    session: Session = Depends(get_session),
) -> VerificationReadRepository:
    """Provide Verification read repository."""

    return VerificationReadRepositorySQLAlchemy(session)


def get_verification_repository(
    session: Session = Depends(get_session),
) -> VerificationRepository:
    """Provide Verification repository."""

    return VerificationRepositorySQLAlchemy(session)


def get_price_list_repository(
    session: Session = Depends(get_session),
) -> PriceListRepository:
    """Provide PriceList repository."""

    return PriceListRepositorySQLAlchemy(session)


def get_repair_repository(
    session: Session = Depends(get_session),
) -> RepairRepository:
    """Provide Repair repository."""

    return RepairRepositorySQLAlchemy(session)


def get_site_repository(
    session: Session = Depends(get_session),
) -> SiteRepository:
    """Provide Site repository."""

    return SiteRepositorySQLAlchemy(session)


def get_user_repository(
    session: Session = Depends(get_session),
) -> UserRepository:
    """Provide User repository."""

    return UserRepositorySQLAlchemy(session)


def get_session_repository(
    session: Session = Depends(get_session),
) -> SessionRepository:
    """Provide authenticated session repository."""

    return SessionRepositorySQLAlchemy(session)


def get_workflow_repository(
    session: Session = Depends(get_session),
) -> WorkflowRepository:
    """Provide Workflow repository."""

    return WorkflowRepositorySQLAlchemy(session)


def get_workflow_instance_repository(
    session: Session = Depends(get_session),
) -> WorkflowInstanceRepository:
    """Provide Workflow instance repository."""

    return WorkflowInstanceRepositorySQLAlchemy(session)


def get_integration_log_repository(
    session: Session = Depends(get_session),
) -> IntegrationLogRepository:
    """Provide IntegrationLog repository."""

    return IntegrationLogRepositorySQLAlchemy(session)
