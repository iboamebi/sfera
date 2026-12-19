"""Request printing or reprinting of instrument labels."""

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class RequestInstrumentLabelPrintCommand:
    """Record a print request for a customer and a set of labels."""

    customer_id: UUID
    label_ids: list[UUID]
