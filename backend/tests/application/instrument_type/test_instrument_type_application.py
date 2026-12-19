from datetime import date
from uuid import UUID, uuid4

import pytest

from app.application.authorization.authorization import AuthorizationError
from app.application.instrument_type.commands.archive_instrument_type import (
    ArchiveInstrumentTypeCommand,
)
from app.application.instrument_type.commands.create_instrument_type import (
    CreateInstrumentTypeCommand,
)
from app.application.instrument_type.commands.restore_instrument_type import (
    RestoreInstrumentTypeCommand,
)
from app.application.instrument_type.commands.update_instrument_type import (
    UpdateInstrumentTypeCommand,
)
from app.application.instrument_type.services.instrument_type_application_service import (
    InstrumentTypeApplicationService,
)
from app.domains.instrument_type.entities.instrument_type import InstrumentType
from app.domains.instrument_type.repositories.instrument_type_repository import (
    InstrumentTypeRepository,
)
from app.domains.user.entities.user import User
from app.domains.user.value_objects.user_role import UserRole
from app.shared.unit_of_work.unit_of_work import UnitOfWork


def make_admin() -> User:
    return User(
        id=uuid4(),
        username="admin",
        password_hash="hash",
        role=UserRole.ADMIN,
    )


def make_operator() -> User:
    return User(
        id=uuid4(),
        username="operator",
        password_hash="hash",
        role=UserRole.OPERATOR,
    )


class FakeInstrumentTypeRepository(InstrumentTypeRepository):
    def __init__(self) -> None:
        self.instrument_types: dict[UUID, InstrumentType] = {}

    def get(self, instrument_type_id: UUID) -> InstrumentType | None:
        return self.instrument_types.get(instrument_type_id)

    def get_all(self) -> list[InstrumentType]:
        return list(self.instrument_types.values())

    def save(self, instrument_type: InstrumentType) -> InstrumentType:
        self.instrument_types[instrument_type.id] = instrument_type
        return instrument_type


class FakeUnitOfWork(UnitOfWork):
    def __init__(self) -> None:
        self.commit_count = 0
        self.rollback_count = 0

    def commit(self) -> None:
        self.commit_count += 1

    def rollback(self) -> None:
        self.rollback_count += 1

    def register_aggregate(
        self,
        aggregate: object,
        operation_id: UUID | None = None,
    ) -> None:
        pass


def test_instrument_type_application_lifecycle():
    repository = FakeInstrumentTypeRepository()
    uow = FakeUnitOfWork()
    service = InstrumentTypeApplicationService(repository, uow)

    admin = make_admin()
    instrument_type = service.create(
        CreateInstrumentTypeCommand(
            name="Pressure gauge",
            manufacturer="ACME",
            model="PG-100",
            measurement_type="Pressure",
            accuracy_class="0.5",
            verification_interval_months=12,
            description="Initial description",
            battery_replacement_allowed=True,
            is_composite=True,
            description_type_number="12345",
            description_type_version="2",
            description_type_date=date(2025, 1, 15),
            description_type_url="https://example.com/type.pdf",
        ),
        admin,
    )

    assert instrument_type.id in repository.instrument_types
    assert instrument_type.name == "Pressure gauge"
    assert instrument_type.battery_replacement_allowed is True
    assert instrument_type.is_composite is True
    assert instrument_type.description_type_number == "12345"
    assert instrument_type.description_type_version == "2"
    assert instrument_type.description_type_date == date(2025, 1, 15)
    assert instrument_type.description_type_url == "https://example.com/type.pdf"
    assert uow.commit_count == 1

    loaded = service.get(instrument_type.id)
    assert loaded == instrument_type

    updated = service.update(
        UpdateInstrumentTypeCommand(
            instrument_type_id=instrument_type.id,
            name="Digital pressure gauge",
            manufacturer="New ACME",
            model="PG-200",
            measurement_type="Pressure",
            accuracy_class="0.2",
            verification_interval_months=24,
            description="Updated description",
            battery_replacement_allowed=False,
            is_composite=False,
            description_type_number="54321",
            description_type_version="3",
            description_type_date=date(2026, 2, 20),
            description_type_url="https://example.com/new-type.pdf",
        ),
        admin,
    )

    assert updated.name == "Digital pressure gauge"
    assert updated.manufacturer == "New ACME"
    assert updated.model == "PG-200"
    assert updated.accuracy_class == "0.2"
    assert updated.verification_interval_months == 24
    assert updated.description == "Updated description"
    assert updated.battery_replacement_allowed is False
    assert updated.is_composite is False
    assert updated.description_type_number == "54321"
    assert updated.description_type_version == "3"
    assert updated.description_type_date == date(2026, 2, 20)
    assert updated.description_type_url == "https://example.com/new-type.pdf"
    assert uow.commit_count == 2

    cleared = service.update(
        UpdateInstrumentTypeCommand(
            instrument_type_id=instrument_type.id,
            description_type_url=None,
            is_composite=True,
            provided_fields=frozenset({"description_type_url", "is_composite"}),
        ),
        admin,
    )
    assert cleared.description_type_url is None
    assert cleared.is_composite is True
    assert cleared.description_type_number == "54321"
    assert uow.commit_count == 3

    archived = service.archive(
        ArchiveInstrumentTypeCommand(instrument_type_id=instrument_type.id),
        admin,
    )
    assert archived.archived is True
    assert uow.commit_count == 4

    restored = service.restore(
        RestoreInstrumentTypeCommand(instrument_type_id=instrument_type.id),
        admin,
    )
    assert restored.archived is False
    assert uow.commit_count == 5


@pytest.mark.parametrize("operation", ["create", "update", "archive", "restore"])
def test_instrument_type_mutations_require_admin(operation: str) -> None:
    repository = FakeInstrumentTypeRepository()
    uow = FakeUnitOfWork()
    service = InstrumentTypeApplicationService(repository, uow)
    admin = make_admin()
    instrument_type = service.create(
        CreateInstrumentTypeCommand(name="Gauge"),
        admin,
    )
    operator = make_operator()

    with pytest.raises(AuthorizationError, match="not authorized"):
        if operation == "create":
            service.create(
                CreateInstrumentTypeCommand(name="Another gauge"),
                operator,
            )
        elif operation == "update":
            service.update(
                UpdateInstrumentTypeCommand(
                    instrument_type_id=instrument_type.id,
                    name="Unauthorized change",
                ),
                operator,
            )
        elif operation == "archive":
            service.archive(
                ArchiveInstrumentTypeCommand(instrument_type_id=instrument_type.id),
                operator,
            )
        else:
            service.archive(
                ArchiveInstrumentTypeCommand(instrument_type_id=instrument_type.id),
                admin,
            )
            service.restore(
                RestoreInstrumentTypeCommand(instrument_type_id=instrument_type.id),
                operator,
            )

    assert instrument_type.name == "Gauge"
    assert instrument_type.archived is (operation == "restore")
