"""
Order API schemas.
"""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.domains.order.value_objects.order_item_operation import OrderItemOperation
from app.domains.order.value_objects.order_number import OrderNumber
from app.domains.order.value_objects.order_status import OrderStatus
from app.domains.verification.value_objects.verification_result import (
    VerificationResult,
)
from app.domains.verification.value_objects.verification_status import (
    VerificationStatus,
)
from app.domains.verification.value_objects.verification_type import VerificationType


class OrderReadinessRead(BaseModel):
    """Computed order readiness state."""

    order_id: UUID
    can_confirm: bool
    blockers: list[str] = Field(default_factory=list)


class OrderCreate(BaseModel):
    """Create order request."""

    number: str
    customer_id: UUID
    planned_issue_at: datetime | None = None
    comment: str | None = None


class OrderUpdate(BaseModel):
    """Update order request."""

    planned_issue_at: datetime | None = None
    comment: str | None = None


class OrderItemVerificationRead(BaseModel):
    """Verification summary included in an order item response."""

    id: UUID
    created_at: datetime
    verification_date: date
    verification_type: VerificationType
    status: VerificationStatus
    result: VerificationResult | None = None
    valid_until: date | None = None
    archived: bool


class OrderItemRead(BaseModel):
    """Order item response."""

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: UUID
    instrument_id: UUID | None = None
    instrument_type_id: UUID | None = None
    instrument_name: str | None = None
    instrument_type_name: str | None = None
    serial_number: str | None = None
    modification: str | None = None
    comment: str | None = None
    requested_operations: list[OrderItemOperation] = Field(default_factory=list)
    verification_ids: list[UUID] = Field(default_factory=list)
    component_instrument_ids: list[UUID] = Field(default_factory=list)
    verifications: list[OrderItemVerificationRead] = Field(default_factory=list)


class OrderRead(BaseModel):
    """Order response."""

    model_config = ConfigDict(
        from_attributes=True,
    )

    id: UUID
    number: str
    customer_id: UUID
    customer_name: str
    status: OrderStatus
    received_at: datetime
    created_at: datetime
    updated_at: datetime
    planned_issue_at: datetime | None = None
    issued_at: datetime | None = None
    comment: str | None = None
    archived: bool
    items: list[OrderItemRead] = Field(default_factory=list)

    @field_validator("number", mode="before")
    @classmethod
    def serialize_order_number(cls, value: str | OrderNumber) -> str:
        """Convert the domain value object to the API string contract."""
        if isinstance(value, OrderNumber):
            return value.value
        return value
