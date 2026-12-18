"""Domain objects for payouts sent to the partner bank."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class TransferStatus(Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


@dataclass
class Transfer:
    id: str
    account: str
    amount_cents: int
    currency: str
    status: TransferStatus = TransferStatus.PENDING
    bank_reference: str | None = None
    failure_reason: str | None = None
    attempts: int = 0
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
