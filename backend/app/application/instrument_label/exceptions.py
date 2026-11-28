"""Instrument label application exceptions."""


class InstrumentLabelNotFoundApplicationError(Exception):
    """Label was not found."""


class InstrumentLabelValueAlreadyExistsApplicationError(Exception):
    """Label value already exists."""


class InstrumentLabelNotAvailableApplicationError(Exception):
    """Label cannot be bound in its current state."""


class InstrumentNotFoundForLabelApplicationError(Exception):
    """Instrument was not found for label binding."""
