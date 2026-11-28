"""Instrument label repository contract."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.domains.instrument_label.entities.instrument_label import InstrumentLabel


class InstrumentLabelRepository(ABC):
    """Persistence contract for instrument labels."""

    @abstractmethod
    def get(self, label_id: UUID) -> InstrumentLabel | None:
        raise NotImplementedError

    @abstractmethod
    def get_by_value(self, value: str) -> InstrumentLabel | None:
        raise NotImplementedError

    @abstractmethod
    def save(self, label: InstrumentLabel) -> InstrumentLabel:
        raise NotImplementedError
