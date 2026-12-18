"""Wires the payout service from settings."""
from payouts.bank_client import BankClient
from payouts.config import Settings
from payouts.retry import RetryPolicy
from payouts.store import InMemoryStore
from payouts.transfers import TransferService


def build_service(settings=None):
    settings = settings or Settings.from_env()
    bank = BankClient(settings.bank_url, settings.bank_timeout_seconds)
    policy = RetryPolicy(max_attempts=settings.bank_max_attempts)
    return TransferService(bank, InMemoryStore(), policy)
