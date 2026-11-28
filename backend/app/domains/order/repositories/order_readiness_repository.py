"""Read repository for order operation readiness."""

from abc import ABC, abstractmethod
from uuid import UUID

from app.domains.order.read_models.order_operation_execution import (
    OrderOperationExecution,
)


class OrderReadinessRepository(ABC):
    """Loads operation execution history for readiness evaluation."""

    @abstractmethod
    def list_executions(self, order_id: UUID) -> list[OrderOperationExecution]:
        """Return all non-archived executions for operations in an order."""
        raise NotImplementedError
