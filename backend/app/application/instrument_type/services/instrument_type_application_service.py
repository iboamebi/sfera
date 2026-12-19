"""Application service for InstrumentType."""

from uuid import UUID, uuid4

from app.application.authorization.authorization import require_role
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
from app.application.instrument_type.exceptions import (
    InstrumentTypeNotFoundApplicationError,
)
from app.domains.instrument_type.entities.instrument_type import InstrumentType
from app.domains.instrument_type.repositories.instrument_type_repository import (
    InstrumentTypeRepository,
)
from app.domains.user.entities.user import User
from app.domains.user.value_objects.user_role import UserRole
from app.shared.unit_of_work.unit_of_work import UnitOfWork


class InstrumentTypeApplicationService:
    """Coordinates InstrumentType use cases."""

    def __init__(
        self,
        repository: InstrumentTypeRepository,
        uow: UnitOfWork,
    ) -> None:
        self._repository = repository
        self._uow = uow

    def create(
        self,
        command: CreateInstrumentTypeCommand,
        user: User,
    ) -> InstrumentType:
        """Create instrument type."""
        require_role(user, UserRole.ADMIN)
        instrument_type = InstrumentType(
            id=uuid4(),
            name=command.name,
            manufacturer=command.manufacturer,
            model=command.model,
            measurement_type=command.measurement_type,
            accuracy_class=command.accuracy_class,
            verification_interval_months=command.verification_interval_months,
            description=command.description,
            battery_replacement_allowed=command.battery_replacement_allowed,
            is_composite=command.is_composite,
            description_type_number=command.description_type_number,
            description_type_version=command.description_type_version,
            description_type_date=command.description_type_date,
            description_type_url=command.description_type_url,
        )

        result = self._repository.save(instrument_type)
        self._uow.commit()
        return result

    def get(self, instrument_type_id: UUID) -> InstrumentType:
        """Get instrument type by identifier."""
        instrument_type = self._repository.get(instrument_type_id)
        if instrument_type is None:
            raise InstrumentTypeNotFoundApplicationError
        return instrument_type

    def get_all(self) -> list[InstrumentType]:
        """Get all instrument types."""
        return self._repository.get_all()

    def update(
        self,
        command: UpdateInstrumentTypeCommand,
        user: User,
    ) -> InstrumentType:
        """Update instrument type."""
        require_role(user, UserRole.ADMIN)
        instrument_type = self.get(command.instrument_type_id)

        if command.provided_fields is None:
            if command.name is not None:
                instrument_type.change_name(command.name)
            for field_name, method_name in (
                ("manufacturer", "change_manufacturer"),
                ("model", "change_model"),
                ("measurement_type", "change_measurement_type"),
                ("accuracy_class", "change_accuracy_class"),
                (
                    "verification_interval_months",
                    "change_verification_interval_months",
                ),
                ("description", "change_description"),
            ):
                value = getattr(command, field_name)
                if value is not None:
                    getattr(instrument_type, method_name)(value)

            if command.battery_replacement_allowed is not None:
                instrument_type.change_battery_replacement_allowed(
                    command.battery_replacement_allowed,
                )
            if command.is_composite is not None:
                instrument_type.change_is_composite(command.is_composite)

            if any(
                value is not None
                for value in (
                    command.description_type_number,
                    command.description_type_version,
                    command.description_type_date,
                    command.description_type_url,
                )
            ):
                instrument_type.change_description_type_reference(
                    number=command.description_type_number,
                    version=command.description_type_version,
                    document_date=command.description_type_date,
                    url=command.description_type_url,
                )
        else:
            if "name" in command.provided_fields and command.name is not None:
                instrument_type.change_name(command.name)

            for field_name, method_name in (
                ("manufacturer", "change_manufacturer"),
                ("model", "change_model"),
                ("measurement_type", "change_measurement_type"),
                ("accuracy_class", "change_accuracy_class"),
                (
                    "verification_interval_months",
                    "change_verification_interval_months",
                ),
                ("description", "change_description"),
            ):
                if field_name in command.provided_fields:
                    getattr(instrument_type, method_name)(
                        getattr(command, field_name),
                    )

            if "battery_replacement_allowed" in command.provided_fields:
                if command.battery_replacement_allowed is not None:
                    instrument_type.change_battery_replacement_allowed(
                        command.battery_replacement_allowed,
                    )

            if "is_composite" in command.provided_fields:
                if command.is_composite is not None:
                    instrument_type.change_is_composite(command.is_composite)

            reference_fields = {
                "description_type_number",
                "description_type_version",
                "description_type_date",
                "description_type_url",
            }
            if reference_fields.intersection(command.provided_fields):
                instrument_type.change_description_type_reference(
                    number=(
                        command.description_type_number
                        if "description_type_number" in command.provided_fields
                        else instrument_type.description_type_number
                    ),
                    version=(
                        command.description_type_version
                        if "description_type_version" in command.provided_fields
                        else instrument_type.description_type_version
                    ),
                    document_date=(
                        command.description_type_date
                        if "description_type_date" in command.provided_fields
                        else instrument_type.description_type_date
                    ),
                    url=(
                        command.description_type_url
                        if "description_type_url" in command.provided_fields
                        else instrument_type.description_type_url
                    ),
                )

        result = self._repository.save(instrument_type)
        self._uow.commit()
        return result

    def archive(
        self,
        command: ArchiveInstrumentTypeCommand,
        user: User,
    ) -> InstrumentType:
        """Archive instrument type."""
        require_role(user, UserRole.ADMIN)
        instrument_type = self.get(command.instrument_type_id)
        instrument_type.archive()
        result = self._repository.save(instrument_type)
        self._uow.commit()
        return result

    def restore(
        self,
        command: RestoreInstrumentTypeCommand,
        user: User,
    ) -> InstrumentType:
        """Restore instrument type."""
        require_role(user, UserRole.ADMIN)
        instrument_type = self.get(command.instrument_type_id)
        instrument_type.restore()
        result = self._repository.save(instrument_type)
        self._uow.commit()
        return result
