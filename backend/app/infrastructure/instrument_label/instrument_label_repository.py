"""SQLAlchemy instrument label repository."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.domains.instrument_label.entities.instrument_label import InstrumentLabel
from app.domains.instrument_label.repositories.instrument_label_repository import (
    InstrumentLabelRepository,
)
from app.infrastructure.mappers.instrument_label_mapper import InstrumentLabelMapper
from app.models.instrument_label import InstrumentLabel as InstrumentLabelModel


class InstrumentLabelRepositorySQLAlchemy(InstrumentLabelRepository):
    """SQLAlchemy repository for instrument labels."""

    def __init__(self, session: Session) -> None:
        self.session = session
        self._mapper = InstrumentLabelMapper()

    def get(self, label_id: UUID) -> InstrumentLabel | None:
        model = (
            self.session.query(InstrumentLabelModel)
            .filter(InstrumentLabelModel.id == label_id)
            .first()
        )
        return None if model is None else self._mapper.to_domain(model)

    def get_by_value(self, value: str) -> InstrumentLabel | None:
        model = (
            self.session.query(InstrumentLabelModel)
            .filter(InstrumentLabelModel.value == value)
            .first()
        )
        return None if model is None else self._mapper.to_domain(model)

    def save(self, label: InstrumentLabel) -> InstrumentLabel:
        model = (
            self.session.query(InstrumentLabelModel)
            .filter(InstrumentLabelModel.id == label.id)
            .first()
        )
        if model is None:
            model = InstrumentLabelModel(id=label.id)
            self.session.add(model)

        self._mapper.to_model(label, model)
        self.session.flush()
        return label
