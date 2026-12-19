"""Issue a batch of instrument labels command."""

from dataclasses import dataclass


@dataclass(frozen=True)
class IssueInstrumentLabelBatchCommand:
    """Request issuance of a bounded batch of QR labels."""

    count: int
