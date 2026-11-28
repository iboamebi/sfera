"""Issue instrument label command."""

from dataclasses import dataclass

from app.domains.instrument_label.entities.instrument_label import LabelType


@dataclass(frozen=True)
class IssueInstrumentLabelCommand:
    """Issue a new unique label value."""

    value: str
    label_type: LabelType
