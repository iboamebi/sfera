"""Application service for instrument labels."""

from uuid import uuid4

from app.application.authorization.authorization import require_role
from app.application.context.operation_context import OperationContext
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
from app.domains.device.repositories.device_repository import DeviceRepository
from app.domains.instrument_label.entities.instrument_label import (
    InstrumentLabel,
    LabelStatus,
)
from app.domains.instrument_label.repositories.instrument_label_repository import (
    InstrumentLabelRepository,
)
from app.domains.user.entities.user import User
from app.domains.user.value_objects.user_role import UserRole
from app.shared.audit.models import AuditOperation, AuditRecord
from app.shared.audit.repositories.audit_operation_repository import (
    AuditOperationRepository,
)
from app.shared.audit.repositories.audit_repository import AuditRepository
from app.shared.unit_of_work.unit_of_work import UnitOfWork


class InstrumentLabelApplicationService:
    """Coordinates instrument label lifecycle operations."""

    def __init__(
        self,
        repository: InstrumentLabelRepository,
        device_repository: DeviceRepository,
        unit_of_work: UnitOfWork,
        audit_operation_repository: AuditOperationRepository,
        audit_repository: AuditRepository,
    ) -> None:
        self._repository = repository
        self._device_repository = device_repository
        self._uow = unit_of_work
        self._audit_operation_repository = audit_operation_repository
        self._audit_repository = audit_repository

    def issue(
        self,
        command: IssueInstrumentLabelCommand,
        user: User,
    ) -> InstrumentLabel:
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)

        value = command.value.strip()
        if not value:
            raise ValueError("Label value must not be empty")

        with self._uow:
            if self._repository.get_by_value(value) is not None:
                raise InstrumentLabelValueAlreadyExistsApplicationError

            label = InstrumentLabel(
                id=uuid4(),
                label_type=command.label_type,
                value=value,
            )
            self._repository.save(label)

            self._audit(
                user=user,
                action="label.issued",
                label=label,
                changes={
                    "status": {"old": None, "new": label.status.value},
                    "value": value,
                    "label_type": label.label_type.value,
                },
            )

        return label

    def get_by_value(self, value: str) -> InstrumentLabel:
        """Find a label by its immutable printed value."""
        label = self._repository.get_by_value(value.strip())
        if label is None:
            raise InstrumentLabelNotFoundApplicationError
        return label

    def bind(
        self,
        command: BindInstrumentLabelCommand,
        user: User,
    ) -> InstrumentLabel:
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)

        with self._uow:
            label = self._repository.get(command.label_id)
            if label is None:
                raise InstrumentLabelNotFoundApplicationError

            if self._device_repository.get(command.instrument_id) is None:
                raise InstrumentNotFoundForLabelApplicationError

            if label.status is not LabelStatus.AVAILABLE:
                raise InstrumentLabelNotAvailableApplicationError

            label.bind(command.instrument_id)
            self._repository.save(label)

            self._audit(
                user=user,
                action="label.bound",
                label=label,
                changes={
                    "status": {"old": "AVAILABLE", "new": "BOUND"},
                    "instrument_id": str(command.instrument_id),
                },
            )

        return label

    def _audit(
        self,
        *,
        user: User,
        action: str,
        label: InstrumentLabel,
        changes: dict[str, object],
    ) -> None:
        operation_context = OperationContext(operation_id=uuid4(), actor_id=user.id)
        self._audit_operation_repository.save(
            AuditOperation(
                operation_id=operation_context.operation_id,
                initiated_by=user.id,
            )
        )
        self._audit_repository.save(
            AuditRecord(
                operation_id=operation_context.operation_id,
                actor_id=user.id,
                action=action,
                entity_type="instrument_label",
                entity_id=label.id,
                changes=changes,
            )
        )
