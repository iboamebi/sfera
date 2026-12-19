"""Instrument label application exceptions."""


class InstrumentLabelNotFoundApplicationError(Exception):
    """Label was not found."""


class InstrumentLabelValueAlreadyExistsApplicationError(Exception):
    """Label value already exists."""


class InstrumentLabelNotAvailableApplicationError(Exception):
    """Label cannot be bound in its current state."""


class InstrumentLabelCannotBeReplacedApplicationError(Exception):
    """Only a bound label can be replaced."""


class InstrumentLabelCannotBeVoidedApplicationError(Exception):
    """Only an available label can be voided."""


class InstrumentLabelReasonRequiredApplicationError(Exception):
    """A non-empty reason is required for replacement or voiding."""


class InstrumentNotFoundForLabelApplicationError(Exception):
    """Instrument was not found for label binding."""


class InstrumentLabelCodeGenerationApplicationError(Exception):
    """A unique label code could not be generated within the retry limit."""
