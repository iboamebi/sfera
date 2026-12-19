from datetime import date

from sqlalchemy import Date, String, Text, false
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base_model import BaseModel


class InstrumentType(BaseModel):
    __tablename__ = "instrument_types"

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    manufacturer: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    model: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    measurement_type: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    accuracy_class: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    verification_interval_months: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    battery_replacement_allowed: Mapped[bool] = mapped_column(
        nullable=False,
        default=False,
        server_default=false(),
    )

    is_composite: Mapped[bool] = mapped_column(
        nullable=False,
        default=False,
        server_default=false(),
    )

    description_type_number: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    description_type_version: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    description_type_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    description_type_url: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True,
    )

    instruments = relationship(
        "Instrument",
        back_populates="instrument_type",
    )
