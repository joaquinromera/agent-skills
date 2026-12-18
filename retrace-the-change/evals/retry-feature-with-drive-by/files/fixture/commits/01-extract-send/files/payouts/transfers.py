"""Submitting transfers to the bank and recording the outcome."""
import logging

from payouts.errors import BankError, ValidationError
from payouts.models import TransferStatus

log = logging.getLogger(__name__)
SUPPORTED_CURRENCIES = {"ARS", "USD"}


class TransferService:
    def __init__(self, bank, store):
        self.bank = bank
        self.store = store

    def submit(self, transfer):
        """Validate, send to the bank, and save the transfer with its final status."""
        self._validate(transfer)
        try:
            transfer.bank_reference = self._send(transfer)
            transfer.status = TransferStatus.SENT
        except BankError as exc:
            log.warning("transfer %s failed: %s", transfer.id, exc)
            transfer.status = TransferStatus.FAILED
            transfer.failure_reason = exc.message
        self.store.save(transfer)
        return transfer

    def _send(self, transfer):
        payload = {"account": transfer.account, "amount_cents": transfer.amount_cents,
                   "currency": transfer.currency, "idempotency_key": transfer.id}
        return self.bank.post_transfer(payload)

    def _validate(self, transfer):
        if transfer.amount_cents <= 0:
            raise ValidationError("amount must be positive")
        if transfer.currency not in SUPPORTED_CURRENCIES:
            raise ValidationError(f"unsupported currency {transfer.currency}")
