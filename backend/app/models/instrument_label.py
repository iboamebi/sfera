import uuid
from enum import StrEnum

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base_model import BaseModel


class LabelType(StrEnum):
    QR = "QR"
    BARCODE = "BARCODE"
    DATAMATRIX = "DATAMATRIX"


class LabelStatus(StrEnum):
    AVAILABLE = "AVAILABLE"
    BOUND = "BOUND"
    REPLACED = "REPLACED"
    VOIDED = "VOIDED"


class InstrumentLabel(BaseModel):
    __tablename__ = "instrument_labels"
    __table_args__ = (
        CheckConstraint(
            "(status = 'AVAILABLE' AND instrument_id IS NULL) "
            "OR (status IN ('BOUND', 'REPLACED') AND instrument_id IS NOT NULL) "
            "OR (status = 'VOIDED' AND instrument_id IS NULL)",
            name="ck_instrument_labels_status_instrument",
        ),
    )

    instrument_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("instruments.id"),
        nullable=True,
    )

    label_type: Mapped[LabelType] = mapped_column(
        SqlEnum(LabelType),
        nullable=False,
    )

    value: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    status: Mapped[LabelStatus] = mapped_column(
        SqlEnum(LabelStatus),
        nullable=False,
    )
