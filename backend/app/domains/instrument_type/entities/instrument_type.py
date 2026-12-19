"""Domain entity: InstrumentType."""

from dataclasses import dataclass
from datetime import date

from app.shared.base.entity import Entity


@dataclass(eq=False, kw_only=True)
class InstrumentType(Entity):
    """Instrument type domain entity."""

    name: str
    manufacturer: str | None = None
    model: str | None = None
    measurement_type: str | None = None
    accuracy_class: str | None = None
    verification_interval_months: int | None = None
    description: str | None = None
    battery_replacement_allowed: bool = False
    is_composite: bool = False
    description_type_number: str | None = None
    description_type_version: str | None = None
    description_type_date: date | None = None
    description_type_url: str | None = None
    archived: bool = False

    def change_name(self, name: str) -> None:
        """Change instrument type name."""
        self.name = name

    def change_manufacturer(self, manufacturer: str | None) -> None:
        """Change instrument type manufacturer."""
        self.manufacturer = manufacturer

    def change_model(self, model: str | None) -> None:
        """Change instrument type model."""
        self.model = model

    def change_measurement_type(self, measurement_type: str | None) -> None:
        """Change instrument type measurement type."""
        self.measurement_type = measurement_type

    def change_accuracy_class(self, accuracy_class: str | None) -> None:
        """Change instrument type accuracy class."""
        self.accuracy_class = accuracy_class

    def change_verification_interval_months(
        self,
        verification_interval_months: int | None,
    ) -> None:
        """Change instrument type verification interval."""
        self.verification_interval_months = verification_interval_months

    def change_description(self, description: str | None) -> None:
        """Change instrument type description."""
        self.description = description

    def change_battery_replacement_allowed(self, allowed: bool) -> None:
        """Set whether battery replacement may be requested for this type."""
        self.battery_replacement_allowed = allowed

    def change_is_composite(self, is_composite: bool) -> None:
        """Set whether this instrument type represents a composite instrument."""
        self.is_composite = is_composite

    def change_description_type_reference(
        self,
        *,
        number: str | None,
        version: str | None,
        document_date: date | None,
        url: str | None,
    ) -> None:
        """Update the external Description of Type reference metadata."""
        self.description_type_number = number
        self.description_type_version = version
        self.description_type_date = document_date
        self.description_type_url = url

    def archive(self) -> None:
        """Archive instrument type."""
        self.archived = True

    def restore(self) -> None:
        """Restore instrument type."""
        self.archived = False
