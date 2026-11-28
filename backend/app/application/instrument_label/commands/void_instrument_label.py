"""Void an unusable, unbound instrument label."""

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class VoidInstrumentLabelCommand:
    """Permanently exclude an available label from the pool."""

    label_id: UUID
    reason: str
