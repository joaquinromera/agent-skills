"""Submitting transfers to the bank and recording the outcome."""
import logging

from payouts.errors import BankError, ValidationError
from payouts.models import TransferStatus
from payouts.retry import RetryPolicy, call_with_retry

log = logging.getLogger(__name__)
SUPPORTED_CURRENCIES = {"ARS", "USD"}


class TransferService:
    def __init__(self, bank, store, retry_policy=None):
        self.bank = bank
        self.store = store
        self.retry_policy = retry_policy or RetryPolicy()

    def submit(self, transfer):
        """Validate, send to the bank, and save the transfer with its final status."""
        self._validate(transfer)
        try:
            transfer.bank_reference = call_with_retry(
                lambda: self._send(transfer), self.retry_policy, on_retry=self._retry_logger(transfer))
            transfer.status = TransferStatus.SENT
        except BankError as exc:
            log.warning("transfer %s failed after %d attempt(s): %s", transfer.id, transfer.attempts, exc)
            transfer.status = TransferStatus.FAILED
            transfer.failure_reason = exc.message
        self.store.save(transfer)
        return transfer

    def _send(self, transfer):
        transfer.attempts += 1
        payload = {"account": transfer.account, "amount_cents": transfer.amount_cents,
                   "currency": transfer.currency, "idempotency_key": transfer.id}
        return self.bank.post_transfer(payload)

    def _retry_logger(self, transfer):
        def log_retry(attempt, exc):
            log.info("transfer %s attempt %d failed (%s); retrying", transfer.id, attempt, exc)
        return log_retry

    def _validate(self, transfer):
        if transfer.amount_cents <= 0:
            raise ValidationError("amount must be positive")
        if transfer.currency not in SUPPORTED_CURRENCIES:
            raise ValidationError(f"unsupported currency {transfer.currency}")
