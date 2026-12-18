import unittest

from payouts.errors import BankError, ValidationError
from payouts.models import Transfer, TransferStatus
from payouts.store import InMemoryStore
from payouts.transfers import TransferService


class FakeBank:
    def __init__(self, outcomes):
        self.outcomes = list(outcomes)
        self.calls = 0

    def post_transfer(self, payload):
        self.calls += 1
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def transfer(**overrides):
    fields = dict(id="t-1", account="AR123", amount_cents=10_000, currency="ARS")
    fields.update(overrides)
    return Transfer(**fields)


class SubmitTest(unittest.TestCase):
    def test_marks_sent_with_the_bank_reference(self):
        service = TransferService(FakeBank(["ref-9"]), InMemoryStore())
        result = service.submit(transfer())
        self.assertEqual((result.status, result.bank_reference), (TransferStatus.SENT, "ref-9"))

    def test_marks_failed_when_the_bank_rejects(self):
        service = TransferService(FakeBank([BankError(422, "bad account")]), InMemoryStore())
        result = service.submit(transfer())
        self.assertEqual((result.status, result.failure_reason), (TransferStatus.FAILED, "bad account"))

    def test_rejects_a_non_positive_amount_before_sending(self):
        bank = FakeBank([])
        with self.assertRaises(ValidationError):
            TransferService(bank, InMemoryStore()).submit(transfer(amount_cents=0))
        self.assertEqual(bank.calls, 0)


if __name__ == "__main__":
    unittest.main()
