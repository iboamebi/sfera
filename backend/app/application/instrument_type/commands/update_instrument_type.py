"""Command: update instrument type."""

from dataclasses import dataclass
from datetime import date
from uuid import UUID


@dataclass(frozen=True)
class UpdateInstrumentTypeCommand:
    """Update instrument type command."""

    instrument_type_id: UUID
    name: str | None = None
    manufacturer: str | None = None
    model: str | None = None
    measurement_type: str | None = None
    accuracy_class: str | None = None
    verification_interval_months: int | None = None
    description: str | None = None
    battery_replacement_allowed: bool | None = None
    is_composite: bool | None = None
    description_type_number: str | None = None
    description_type_version: str | None = None
    description_type_date: date | None = None
    description_type_url: str | None = None
    provided_fields: frozenset[str] | None = None
