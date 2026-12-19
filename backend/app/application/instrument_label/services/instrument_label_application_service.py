"""Application service for instrument labels."""

import secrets
from uuid import UUID, uuid4

from app.application.authorization.authorization import require_role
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
    InstrumentLabelCannotBeReplacedApplicationError,
    InstrumentLabelCannotBeVoidedApplicationError,
    InstrumentLabelCodeGenerationApplicationError,
    InstrumentLabelCustomerNotFoundApplicationError,
    InstrumentLabelCannotBePrintedApplicationError,
    InstrumentLabelNotAvailableApplicationError,
    InstrumentLabelNotFoundApplicationError,
    InstrumentLabelReasonRequiredApplicationError,
    InstrumentLabelValueAlreadyExistsApplicationError,
    InstrumentNotFoundForLabelApplicationError,
)
from app.domains.customer.repositories.customer_repository import CustomerRepository
from app.domains.device.repositories.device_repository import DeviceRepository
from app.domains.instrument_label.entities.instrument_label import (
    InstrumentLabel,
    LabelStatus,
    LabelType,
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


LABEL_CODE_ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
LABEL_CODE_LENGTH = 16
LABEL_CODE_GENERATION_ATTEMPTS = 10


class InstrumentLabelApplicationService:
    """Coordinates instrument label lifecycle operations."""

    def __init__(
        self,
        repository: InstrumentLabelRepository,
        device_repository: DeviceRepository,
        customer_repository: CustomerRepository,
        unit_of_work: UnitOfWork,
        audit_operation_repository: AuditOperationRepository,
        audit_repository: AuditRepository,
    ) -> None:
        self._repository = repository
        self._device_repository = device_repository
        self._customer_repository = customer_repository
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

    def issue_batch(
        self,
        command: IssueInstrumentLabelBatchCommand,
        user: User,
    ) -> list[InstrumentLabel]:
        """Atomically issue a batch of unique QR labels."""
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)
        if not 1 <= command.count <= 500:
            raise ValueError("Label batch size must be between 1 and 500")

        labels: list[InstrumentLabel] = []
        generated_values: set[str] = set()

        with self._uow:
            for _ in range(command.count):
                for _attempt in range(LABEL_CODE_GENERATION_ATTEMPTS):
                    value = "".join(
                        secrets.choice(LABEL_CODE_ALPHABET)
                        for _ in range(LABEL_CODE_LENGTH)
                    )
                    if (
                        value not in generated_values
                        and self._repository.get_by_value(value) is None
                    ):
                        break
                else:
                    raise InstrumentLabelCodeGenerationApplicationError

                generated_values.add(value)
                label = InstrumentLabel(
                    id=uuid4(),
                    label_type=LabelType.QR,
                    value=value,
                )
                self._repository.save(label)
                labels.append(label)

            operation = AuditOperation(initiated_by=user.id)
            self._audit_operation_repository.save(operation)
            for label in labels:
                self._audit_repository.save(
                    AuditRecord(
                        operation_id=operation.operation_id,
                        actor_id=user.id,
                        action="label.issued",
                        entity_type="instrument_label",
                        entity_id=label.id,
                        changes={
                            "status": {"old": None, "new": label.status.value},
                            "value": label.value,
                            "label_type": label.label_type.value,
                            "batch_size": command.count,
                        },
                    )
                )

        return labels


    def request_print(
        self,
        command: RequestInstrumentLabelPrintCommand,
        user: User,
    ) -> list[InstrumentLabel]:
        """Record a print or reprint request for existing labels."""
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)
        if (
            not 1 <= len(command.label_ids) <= 500
            or len(set(command.label_ids)) != len(command.label_ids)
        ):
            raise ValueError("Print request must contain 1 to 500 unique labels")

        with self._uow:
            customer = self._customer_repository.get(command.customer_id)
            if customer is None:
                raise InstrumentLabelCustomerNotFoundApplicationError

            labels: list[InstrumentLabel] = []
            for label_id in command.label_ids:
                label = self._repository.get(label_id)
                if label is None:
                    raise InstrumentLabelNotFoundApplicationError
                if label.status not in {LabelStatus.AVAILABLE, LabelStatus.BOUND}:
                    raise InstrumentLabelCannotBePrintedApplicationError
                if label.status is LabelStatus.BOUND:
                    if label.instrument_id is None:
                        raise InstrumentLabelCannotBePrintedApplicationError
                    device = self._device_repository.get(label.instrument_id)
                    if device is None or device.customer_id != customer.id:
                        raise InstrumentLabelCannotBePrintedApplicationError
                labels.append(label)

            operation = AuditOperation(initiated_by=user.id)
            self._audit_operation_repository.save(operation)
            for label in labels:
                self._audit_repository.save(
                    AuditRecord(
                        operation_id=operation.operation_id,
                        actor_id=user.id,
                        action="label.print_requested",
                        entity_type="instrument_label",
                        entity_id=label.id,
                        changes={
                            "label_value": label.value,
                            "customer_id": str(customer.id),
                            "customer_name": customer.name,
                            "label_status": label.status.value,
                        },
                    )
                )

        return labels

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

    def replace(
        self,
        command: ReplaceInstrumentLabelCommand,
        user: User,
    ) -> InstrumentLabel:
        """Replace a bound label with an available label for the same instrument."""
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)
        reason = command.reason.strip()
        if not reason:
            raise InstrumentLabelReasonRequiredApplicationError
        if command.old_label_id == command.new_label_id:
            raise InstrumentLabelCannotBeReplacedApplicationError

        with self._uow:
            old_label = self._repository.get(command.old_label_id)
            new_label = self._repository.get(command.new_label_id)
            if old_label is None or new_label is None:
                raise InstrumentLabelNotFoundApplicationError

            if (
                old_label.status is not LabelStatus.BOUND
                or old_label.instrument_id is None
            ):
                raise InstrumentLabelCannotBeReplacedApplicationError
            if (
                new_label.status is not LabelStatus.AVAILABLE
                or new_label.instrument_id is not None
            ):
                raise InstrumentLabelNotAvailableApplicationError

            instrument_id = old_label.instrument_id
            old_label.mark_replaced()
            new_label.bind(instrument_id)
            self._repository.save(old_label)
            self._repository.save(new_label)

            operation = AuditOperation(initiated_by=user.id)
            self._audit_operation_repository.save(operation)
            self._audit_repository.save(
                AuditRecord(
                    operation_id=operation.operation_id,
                    actor_id=user.id,
                    action="label.replaced",
                    entity_type="instrument_label",
                    entity_id=old_label.id,
                    changes={
                        "status": {"old": "BOUND", "new": "REPLACED"},
                        "replacement_label_id": str(new_label.id),
                        "instrument_id": str(instrument_id),
                    },
                    reason=reason,
                )
            )
            self._audit_repository.save(
                AuditRecord(
                    operation_id=operation.operation_id,
                    actor_id=user.id,
                    action="label.bound",
                    entity_type="instrument_label",
                    entity_id=new_label.id,
                    changes={
                        "status": {"old": "AVAILABLE", "new": "BOUND"},
                        "instrument_id": str(instrument_id),
                        "replaced_label_id": str(old_label.id),
                    },
                    reason=reason,
                )
            )

        return new_label

    def void(
        self,
        command: VoidInstrumentLabelCommand,
        user: User,
    ) -> InstrumentLabel:
        """Permanently exclude a damaged or misprinted available label."""
        require_role(user, UserRole.OPERATOR, UserRole.ADMIN)
        reason = command.reason.strip()
        if not reason:
            raise InstrumentLabelReasonRequiredApplicationError

        with self._uow:
            label = self._repository.get(command.label_id)
            if label is None:
                raise InstrumentLabelNotFoundApplicationError
            if (
                label.status is not LabelStatus.AVAILABLE
                or label.instrument_id is not None
            ):
                raise InstrumentLabelCannotBeVoidedApplicationError

            label.void()
            self._repository.save(label)
            self._audit(
                user=user,
                action="label.voided",
                label=label,
                changes={
                    "status": {"old": "AVAILABLE", "new": "VOIDED"},
                },
                reason=reason,
            )

        return label

    def _audit(
        self,
        *,
        user: User,
        action: str,
        label: InstrumentLabel,
        changes: dict[str, object],
        reason: str | None = None,
    ) -> None:
        operation = AuditOperation(initiated_by=user.id)
        self._audit_operation_repository.save(operation)
        self._audit_repository.save(
            AuditRecord(
                operation_id=operation.operation_id,
                actor_id=user.id,
                action=action,
                entity_type="instrument_label",
                entity_id=label.id,
                changes=changes,
                reason=reason,
            )
        )
