"""Errors raised while preparing or sending transfers."""


class BankError(Exception):
    """The bank rejected a request or could not be reached (status 0)."""

    def __init__(self, status, message):
        super().__init__(f"bank returned {status}: {message}")
        self.status = status
        self.message = message


class ValidationError(Exception):
    """A transfer is not valid and was never sent."""
