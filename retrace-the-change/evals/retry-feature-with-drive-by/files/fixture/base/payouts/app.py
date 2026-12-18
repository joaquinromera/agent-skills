"""Wires the payout service from settings."""
from payouts.bank_client import BankClient
from payouts.config import Settings
from payouts.store import InMemoryStore
from payouts.transfers import TransferService


def build_service(settings=None):
    settings = settings or Settings.from_env()
    bank = BankClient(settings.bank_url, settings.bank_timeout_seconds)
    return TransferService(bank, InMemoryStore())
