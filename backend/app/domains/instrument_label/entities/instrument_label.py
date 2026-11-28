"""Instrument label domain entity."""

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID


class LabelStatus(StrEnum):
    AVAILABLE = "AVAILABLE"
    BOUND = "BOUND"
    REPLACED = "REPLACED"
    VOIDED = "VOIDED"


class LabelType(StrEnum):
    QR = "QR"
    BARCODE = "BARCODE"
    DATAMATRIX = "DATAMATRIX"


@dataclass
class InstrumentLabel:
    """A physical identification label."""

    id: UUID
    label_type: LabelType
    value: str
    status: LabelStatus = LabelStatus.AVAILABLE
    instrument_id: UUID | None = None

    def bind(self, instrument_id: UUID) -> None:
        if self.status is not LabelStatus.AVAILABLE:
            raise ValueError("Only an available label can be bound")
        if self.instrument_id is not None:
            raise ValueError("Available label cannot already reference an instrument")
        self.instrument_id = instrument_id
        self.status = LabelStatus.BOUND
