"""Instrument label mapper."""

from app.domains.instrument_label.entities.instrument_label import InstrumentLabel
from app.infrastructure.mappers.base_mapper import BaseMapper
from app.models.instrument_label import InstrumentLabel as InstrumentLabelModel


class InstrumentLabelMapper(BaseMapper[InstrumentLabel, InstrumentLabelModel]):
    """Map instrument labels between domain and persistence."""

    def to_domain(self, model: InstrumentLabelModel) -> InstrumentLabel:
        return InstrumentLabel(
            id=model.id,
            label_type=model.label_type,
            value=model.value,
            status=model.status,
            instrument_id=model.instrument_id,
        )

    def to_model(
        self,
        entity: InstrumentLabel,
        model: InstrumentLabelModel,
    ) -> InstrumentLabelModel:
        model.label_type = entity.label_type
        model.value = entity.value
        model.status = entity.status
        model.instrument_id = entity.instrument_id
        return model
