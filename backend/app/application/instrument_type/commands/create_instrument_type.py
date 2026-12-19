"""Command: create instrument type."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class CreateInstrumentTypeCommand:
    """Create instrument type command."""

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
