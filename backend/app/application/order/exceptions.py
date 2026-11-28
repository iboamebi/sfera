"""
Application exceptions for Order.
"""


class OrderNotFoundApplicationError(Exception):
    """Order not found application error."""


class InstrumentAlreadyInActiveOrderApplicationError(Exception):
    """Instrument already belongs to another active order."""


class InstrumentCustomerMismatchApplicationError(Exception):
    """Instrument does not belong to the order customer."""


class InstrumentAlreadyInOrderApplicationError(Exception):
    """An instrument with the same serial number already belongs to this order."""


class OrderCannotAcceptNewWorkApplicationError(Exception):
    """Raised when the order status does not allow new or resumed work."""
