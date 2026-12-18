"""Retrying bank calls that fail for reasons that may go away on their own."""
import random
import time
from dataclasses import dataclass

from payouts.errors import BankError


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 3
    base_delay_seconds: float = 0.5
    max_delay_seconds: float = 8.0

    def delay_before(self, attempt):
        """Seconds to wait before attempt 2, 3, ...: doubling each time, capped, fully jittered."""
        ceiling = min(self.max_delay_seconds, self.base_delay_seconds * 2 ** (attempt - 2))
        return random.uniform(0, ceiling)


def call_with_retry(call, policy, sleep=time.sleep, on_retry=None):
    """Run call(); after a transient BankError wait and run it again, up to max_attempts."""
    for attempt in range(1, policy.max_attempts + 1):
        try:
            return call()
        except BankError as exc:
            if not exc.is_transient or attempt == policy.max_attempts:
                raise
            if on_retry:
                on_retry(attempt, exc)
            sleep(policy.delay_before(attempt + 1))
