"""Keeps transfers in memory; the production store has the same interface."""


class InMemoryStore:
    def __init__(self):
        self._transfers = {}

    def save(self, transfer):
        self._transfers[transfer.id] = transfer

    def get(self, transfer_id):
        return self._transfers.get(transfer_id)
