"""Pydantic schemas for instrument labels."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.domains.instrument_label.entities.instrument_label import (
    LabelStatus,
    LabelType,
)


class InstrumentLabelIssue(BaseModel):
    """Request to issue a unique physical label."""

    value: str = Field(min_length=1, max_length=255)
    label_type: LabelType


class InstrumentLabelBind(BaseModel):
    """Request to bind an available label to an instrument card."""

    instrument_id: UUID


class InstrumentLabelRead(BaseModel):
    """Instrument label response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    label_type: LabelType
    value: str
    status: LabelStatus
    instrument_id: UUID | None
