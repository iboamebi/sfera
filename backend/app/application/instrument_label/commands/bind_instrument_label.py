"""Bind instrument label command."""

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class BindInstrumentLabelCommand:
    """Bind an available label to an instrument."""

    label_id: UUID
    instrument_id: UUID
