"""Instrument label mapper."""

from app.domains.instrument_label.entities.instrument_label import (
    InstrumentLabel,
    LabelStatus,
    LabelType,
)
from app.infrastructure.mappers.base_mapper import BaseMapper
from app.models.instrument_label import InstrumentLabel as InstrumentLabelModel
from app.models.instrument_label import LabelStatus as ModelLabelStatus
from app.models.instrument_label import LabelType as ModelLabelType


class InstrumentLabelMapper(BaseMapper[InstrumentLabel, InstrumentLabelModel]):
    """Map instrument labels between domain and persistence."""

    def to_domain(self, model: InstrumentLabelModel) -> InstrumentLabel:
        return InstrumentLabel(
            id=model.id,
            label_type=LabelType(model.label_type.value),
            value=model.value,
            status=LabelStatus(model.status.value),
            instrument_id=model.instrument_id,
        )

    def to_model(
        self,
        entity: InstrumentLabel,
        model: InstrumentLabelModel,
    ) -> InstrumentLabelModel:
        model.label_type = ModelLabelType(entity.label_type.value)
        model.value = entity.value
        model.status = ModelLabelStatus(entity.status.value)
        model.instrument_id = entity.instrument_id
        return model
