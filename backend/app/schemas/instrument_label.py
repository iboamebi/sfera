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


class InstrumentLabelBatchIssue(BaseModel):
    """Request to issue a batch of unique QR labels."""

    count: int = Field(ge=1, le=500)


class InstrumentLabelPrintRequest(BaseModel):
    """Request to print or reprint existing instrument labels."""

    customer_id: UUID
    label_ids: list[UUID] = Field(min_length=1, max_length=500)


class InstrumentLabelBind(BaseModel):
    """Request to bind an available label to an instrument card."""

    instrument_id: UUID


class InstrumentLabelReplace(BaseModel):
    """Request to replace a bound label with another issued label."""

    new_label_id: UUID
    reason: str = Field(min_length=1, max_length=1000)


class InstrumentLabelVoid(BaseModel):
    """Request to permanently void an unusable available label."""

    reason: str = Field(min_length=1, max_length=1000)


class InstrumentLabelRead(BaseModel):
    """Instrument label response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    label_type: LabelType
    value: str
    status: LabelStatus
    instrument_id: UUID | None
