from uuid import UUID, uuid4

import pytest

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
    InstrumentLabelNotAvailableApplicationError,
    InstrumentLabelReasonRequiredApplicationError,
)
from app.application.instrument_label.services import (
    instrument_label_application_service as label_service,
)
from app.domains.customer.entities.customer import Customer
from app.domains.customer.repositories.customer_repository import CustomerRepository
from app.domains.device.entities.device import Device
from app.domains.device.repositories.device_repository import DeviceRepository
from app.domains.device.value_objects.serial_number import SerialNumber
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


class FakeLabelRepository(InstrumentLabelRepository):
    def __init__(self, *labels: InstrumentLabel) -> None:
        self.labels = {label.id: label for label in labels}
        self.saved: list[InstrumentLabel] = []

    def get(self, label_id: UUID) -> InstrumentLabel | None:
        return self.labels.get(label_id)

    def get_by_value(self, value: str) -> InstrumentLabel | None:
        return next(
            (label for label in self.labels.values() if label.value == value),
            None,
        )

    def save(self, label: InstrumentLabel) -> InstrumentLabel:
        self.labels[label.id] = label
        self.saved.append(label)
        return label


class FakeCustomerRepository(CustomerRepository):
    def __init__(self, customer: Customer) -> None:
        self.customer = customer

    def get(self, customer_id: UUID, include_archived: bool = False) -> Customer | None:
        if self.customer.id != customer_id:
            return None
        if self.customer.archived and not include_archived:
            return None
        return self.customer

    def get_all(self, include_archived: bool = False) -> list[Customer]:
        if self.customer.archived and not include_archived:
            return []
        return [self.customer]

    def save(self, customer: Customer) -> Customer:
        self.customer = customer
        return customer


class FakeDeviceRepository(DeviceRepository):
    def __init__(self, device: Device) -> None:
        self.device = device

    def get(self, device_id: UUID) -> Device | None:
        return self.device if self.device.id == device_id else None

    def list(self) -> list[Device]:
        return [self.device]

    def exists_by_customer_type_and_serial_number(
        self,
        customer_id: UUID,
        instrument_type_id: UUID,
        serial_number: str,
        exclude_device_id: UUID | None = None,
    ) -> bool:
        return False

    def save(self, device: Device) -> None:
        self.device = device


class FakeUnitOfWork(UnitOfWork):
    def __init__(self) -> None:
        self.committed = False
        self.rolled_back = False

    def commit(self) -> None:
        self.committed = True

    def rollback(self) -> None:
        self.rolled_back = True

    def register_aggregate(
        self,
        aggregate: object,
        operation_id: UUID | None = None,
    ) -> None:
        pass


class FakeAuditOperationRepository(AuditOperationRepository):
    def __init__(self) -> None:
        self.operations: list[AuditOperation] = []

    def save(self, operation: AuditOperation) -> None:
        self.operations.append(operation)


class FakeAuditRepository(AuditRepository):
    def __init__(self) -> None:
        self.records: list[AuditRecord] = []

    def save(self, record: AuditRecord) -> None:
        self.records.append(record)


def make_service(
    *labels: InstrumentLabel,
    customer_id: UUID | None = None,
    instrument_id: UUID | None = None,
    device_customer_id: UUID | None = None,
) -> tuple[
    label_service.InstrumentLabelApplicationService,
    FakeLabelRepository,
    FakeUnitOfWork,
    FakeAuditOperationRepository,
    FakeAuditRepository,
]:
    customer_id = customer_id or uuid4()
    device = Device(
        id=instrument_id or uuid4(),
        instrument_type_id=uuid4(),
        customer_id=device_customer_id or customer_id,
        serial_number=SerialNumber("SN-001"),
    )
    repository = FakeLabelRepository(*labels)
    uow = FakeUnitOfWork()
    operations = FakeAuditOperationRepository()
    records = FakeAuditRepository()
    service = label_service.InstrumentLabelApplicationService(
        repository,
        FakeDeviceRepository(device),
        FakeCustomerRepository(Customer(id=customer_id, name="Test customer")),
        uow,
        operations,
        records,
    )
    return service, repository, uow, operations, records


def make_label(
    *,
    status: LabelStatus = LabelStatus.AVAILABLE,
    instrument_id: UUID | None = None,
) -> InstrumentLabel:
    return InstrumentLabel(
        id=uuid4(),
        label_type=LabelType.QR,
        value=f"label-{uuid4()}",
        status=status,
        instrument_id=instrument_id,
    )


def make_user() -> User:
    return User(
        id=uuid4(),
        username="label-operator",
        password_hash="hash",
        role=UserRole.OPERATOR,
    )


def test_replace_label_keeps_instrument_and_records_both_sides_of_replacement() -> None:
    instrument_id = uuid4()
    old_label = make_label(status=LabelStatus.BOUND, instrument_id=instrument_id)
    new_label = make_label()
    service, repository, uow, operations, records = make_service(old_label, new_label)
    user = make_user()

    result = service.replace(
        ReplaceInstrumentLabelCommand(
            old_label_id=old_label.id,
            new_label_id=new_label.id,
            reason="Damaged sticker",
        ),
        user,
    )

    assert result is new_label
    assert old_label.status is LabelStatus.REPLACED
    assert old_label.instrument_id == instrument_id
    assert new_label.status is LabelStatus.BOUND
    assert new_label.instrument_id == instrument_id
    assert repository.saved == [old_label, new_label]
    assert uow.committed
    assert not uow.rolled_back
    assert len(operations.operations) == 1
    assert len(records.records) == 2

    old_record, new_record = records.records
    assert old_record.action == "label.replaced"
    assert old_record.entity_id == old_label.id
    assert old_record.reason == "Damaged sticker"
    assert old_record.changes["replacement_label_id"] == str(new_label.id)
    assert new_record.action == "label.bound"
    assert new_record.entity_id == new_label.id
    assert new_record.changes["replaced_label_id"] == str(old_label.id)
    assert old_record.operation_id == new_record.operation_id
    assert old_record.operation_id == operations.operations[0].operation_id


def test_replace_label_rejects_non_bound_old_label() -> None:
    old_label = make_label()
    new_label = make_label()
    service, repository, uow, operations, records = make_service(old_label, new_label)

    with pytest.raises(InstrumentLabelCannotBeReplacedApplicationError):
        service.replace(
            ReplaceInstrumentLabelCommand(
                old_label_id=old_label.id,
                new_label_id=new_label.id,
                reason="Replacement",
            ),
            make_user(),
        )

    assert old_label.status is LabelStatus.AVAILABLE
    assert new_label.status is LabelStatus.AVAILABLE
    assert repository.saved == []
    assert uow.rolled_back
    assert operations.operations == []
    assert records.records == []


def test_replace_label_requires_available_new_label() -> None:
    instrument_id = uuid4()
    old_label = make_label(status=LabelStatus.BOUND, instrument_id=instrument_id)
    new_label = make_label(status=LabelStatus.VOIDED)
    service, repository, uow, operations, records = make_service(old_label, new_label)

    with pytest.raises(InstrumentLabelNotAvailableApplicationError):
        service.replace(
            ReplaceInstrumentLabelCommand(
                old_label_id=old_label.id,
                new_label_id=new_label.id,
                reason="Replacement",
            ),
            make_user(),
        )

    assert old_label.status is LabelStatus.BOUND
    assert new_label.status is LabelStatus.VOIDED
    assert repository.saved == []
    assert uow.rolled_back
    assert operations.operations == []
    assert records.records == []


def test_replace_label_requires_reason() -> None:
    instrument_id = uuid4()
    old_label = make_label(status=LabelStatus.BOUND, instrument_id=instrument_id)
    new_label = make_label()
    service, _, uow, operations, records = make_service(old_label, new_label)

    with pytest.raises(InstrumentLabelReasonRequiredApplicationError):
        service.replace(
            ReplaceInstrumentLabelCommand(
                old_label_id=old_label.id,
                new_label_id=new_label.id,
                reason="  ",
            ),
            make_user(),
        )

    assert not uow.committed
    assert not uow.rolled_back
    assert operations.operations == []
    assert records.records == []


def test_void_available_label_records_reason_and_status_transition() -> None:
    label = make_label()
    service, repository, uow, operations, records = make_service(label)
    user = make_user()

    result = service.void(
        VoidInstrumentLabelCommand(
            label_id=label.id,
            reason="Misprinted QR code",
        ),
        user,
    )

    assert result is label
    assert label.status is LabelStatus.VOIDED
    assert label.instrument_id is None
    assert repository.saved == [label]
    assert uow.committed
    assert not uow.rolled_back
    assert len(operations.operations) == 1
    assert len(records.records) == 1
    record = records.records[0]
    assert record.action == "label.voided"
    assert record.entity_id == label.id
    assert record.actor_id == user.id
    assert record.reason == "Misprinted QR code"
    assert record.changes["status"] == {"old": "AVAILABLE", "new": "VOIDED"}


@pytest.mark.parametrize(
    "status",
    [LabelStatus.BOUND, LabelStatus.REPLACED, LabelStatus.VOIDED],
)
def test_void_rejects_labels_outside_available_pool(status: LabelStatus) -> None:
    instrument_id = (
        uuid4() if status in {LabelStatus.BOUND, LabelStatus.REPLACED} else None
    )
    label = make_label(status=status, instrument_id=instrument_id)
    service, repository, uow, operations, records = make_service(label)

    with pytest.raises(InstrumentLabelCannotBeVoidedApplicationError):
        service.void(
            VoidInstrumentLabelCommand(
                label_id=label.id,
                reason="Cannot reuse",
            ),
            make_user(),
        )

    assert label.status is status
    assert repository.saved == []
    assert uow.rolled_back
    assert operations.operations == []
    assert records.records == []


def test_void_requires_reason() -> None:
    label = make_label()
    service, _, uow, operations, records = make_service(label)

    with pytest.raises(InstrumentLabelReasonRequiredApplicationError):
        service.void(
            VoidInstrumentLabelCommand(label_id=label.id, reason=" "),
            make_user(),
        )

    assert not uow.committed
    assert not uow.rolled_back
    assert operations.operations == []
    assert records.records == []


def test_issue_batch_generates_unique_qr_labels_and_groups_audit_records() -> None:
    service, repository, uow, operations, records = make_service()
    user = make_user()

    result = service.issue_batch(IssueInstrumentLabelBatchCommand(count=20), user)

    assert len(result) == 20
    assert len({label.value for label in result}) == 20
    assert all(len(label.value) == 16 for label in result)
    assert all(
        set(label.value) <= set("0123456789ABCDEFGHJKMNPQRSTVWXYZ")
        for label in result
    )
    assert all(label.label_type is LabelType.QR for label in result)
    assert all(label.status is LabelStatus.AVAILABLE for label in result)
    assert len(repository.saved) == 20
    assert uow.committed
    assert not uow.rolled_back
    assert len(operations.operations) == 1
    assert len(records.records) == 20
    assert {record.operation_id for record in records.records} == {
        operations.operations[0].operation_id
    }
    assert all(record.action == "label.issued" for record in records.records)
    assert all(record.actor_id == user.id for record in records.records)


def test_issue_batch_rolls_back_when_unique_code_cannot_be_generated(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    existing_value = "0" * 16
    existing_label = InstrumentLabel(
        id=uuid4(),
        label_type=LabelType.QR,
        value=existing_value,
    )
    service, repository, uow, operations, records = make_service(existing_label)
    monkeypatch.setattr(label_service.secrets, "choice", lambda alphabet: "0")

    with pytest.raises(InstrumentLabelCodeGenerationApplicationError):
        service.issue_batch(IssueInstrumentLabelBatchCommand(count=1), make_user())

    assert repository.saved == []
    assert uow.rolled_back
    assert not uow.committed
    assert operations.operations == []
    assert records.records == []


def test_request_print_records_customer_and_label_for_reprint_audit() -> None:
    instrument_id = uuid4()
    available = make_label()
    bound = make_label(status=LabelStatus.BOUND, instrument_id=instrument_id)
    customer_id = uuid4()
    service, repository, uow, operations, records = make_service(
        available,
        bound,
        customer_id=customer_id,
        instrument_id=instrument_id,
    )
    user = make_user()

    result = service.request_print(
        RequestInstrumentLabelPrintCommand(
            label_ids=[available.id, bound.id],
            customer_id=customer_id,
        ),
        user,
    )

    assert result == [available, bound]
    assert repository.saved == []
    assert uow.committed
    assert len(operations.operations) == 1
    assert len(records.records) == 2
    assert {record.action for record in records.records} == {"label.print_requested"}
    assert {record.operation_id for record in records.records} == {
        operations.operations[0].operation_id
    }
    assert all(record.actor_id == user.id for record in records.records)
    assert all(
        record.changes["customer_id"] == str(customer_id)
        for record in records.records
    )
    assert all(
        record.changes["customer_name"] == "Test customer"
        for record in records.records
    )


@pytest.mark.parametrize("status", [LabelStatus.REPLACED, LabelStatus.VOIDED])
def test_request_print_rejects_replaced_or_voided_label(status: LabelStatus) -> None:
    instrument_id = uuid4() if status is LabelStatus.REPLACED else None
    label = make_label(status=status, instrument_id=instrument_id)
    customer_id = uuid4()
    service, repository, uow, operations, records = make_service(
        label,
        customer_id=customer_id,
    )

    with pytest.raises(label_service.InstrumentLabelCannotBePrintedApplicationError):
        service.request_print(
            RequestInstrumentLabelPrintCommand(
                label_ids=[label.id],
                customer_id=customer_id,
            ),
            make_user(),
        )

    assert repository.saved == []
    assert uow.rolled_back
    assert operations.operations == []
    assert records.records == []


def test_request_print_rejects_duplicate_label_ids() -> None:
    label = make_label()
    service, _, uow, operations, records = make_service(label)

    with pytest.raises(ValueError):
        service.request_print(
            RequestInstrumentLabelPrintCommand(
                label_ids=[label.id, label.id],
                customer_id=uuid4(),
            ),
            make_user(),
        )

    assert not uow.committed
    assert operations.operations == []
    assert records.records == []


def test_request_print_rejects_bound_label_for_another_customer() -> None:
    instrument_id = uuid4()
    customer_id = uuid4()
    other_customer_id = uuid4()
    label = make_label(status=LabelStatus.BOUND, instrument_id=instrument_id)
    service, repository, uow, operations, records = make_service(
        label,
        customer_id=customer_id,
        instrument_id=instrument_id,
        device_customer_id=other_customer_id,
    )

    with pytest.raises(label_service.InstrumentLabelCannotBePrintedApplicationError):
        service.request_print(
            RequestInstrumentLabelPrintCommand(
                label_ids=[label.id],
                customer_id=customer_id,
            ),
            make_user(),
        )

    assert repository.saved == []
    assert uow.rolled_back
    assert operations.operations == []
    assert records.records == []
