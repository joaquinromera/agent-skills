"""Errors raised while preparing or sending transfers."""

# 0 is a connection failure or timeout; the rest are throttling and gateway errors.
TRANSIENT_STATUSES = frozenset({0, 429, 502, 503, 504})


class BankError(Exception):
    """The bank rejected a request or could not be reached (status 0)."""

    def __init__(self, status, message):
        super().__init__(f"bank returned {status}: {message}")
        self.status = status
        self.message = message

    @property
    def is_transient(self):
        """True when the same request may succeed if sent again later."""
        return self.status in TRANSIENT_STATUSES


class ValidationError(Exception):
    """A transfer is not valid and was never sent."""
