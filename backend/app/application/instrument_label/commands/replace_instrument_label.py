"""Replace an active instrument label with another issued label."""

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ReplaceInstrumentLabelCommand:
    """Replace a bound label while preserving the instrument identity."""

    old_label_id: UUID
    new_label_id: UUID
    reason: str
