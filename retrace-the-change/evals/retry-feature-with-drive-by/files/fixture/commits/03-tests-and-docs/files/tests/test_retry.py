import unittest
from unittest import mock

from payouts.errors import BankError
from payouts.retry import RetryPolicy, call_with_retry


class Flaky:
    def __init__(self, *outcomes):
        self.outcomes = list(outcomes)
        self.calls = 0

    def __call__(self):
        self.calls += 1
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


class CallWithRetryTest(unittest.TestCase):
    def setUp(self):
        self.sleeps = []

    def run_call(self, call, attempts=3):
        return call_with_retry(call, RetryPolicy(max_attempts=attempts), sleep=self.sleeps.append)

    def test_retries_transient_errors_until_one_succeeds(self):
        call = Flaky(BankError(503, "busy"), BankError(0, "timed out"), "ref-1")
        self.assertEqual(self.run_call(call), "ref-1")
        self.assertEqual((call.calls, len(self.sleeps)), (3, 2))

    def test_gives_up_after_max_attempts(self):
        call = Flaky(*[BankError(503, "busy")] * 3)
        with self.assertRaises(BankError):
            self.run_call(call)
        self.assertEqual(call.calls, 3)

    def test_does_not_retry_a_rejection(self):
        call = Flaky(BankError(422, "bad account"))
        with self.assertRaises(BankError):
            self.run_call(call)
        self.assertEqual((call.calls, self.sleeps), (1, []))


class DelayTest(unittest.TestCase):
    def test_delay_doubles_and_is_capped(self):
        policy = RetryPolicy(base_delay_seconds=0.5, max_delay_seconds=1.5)
        with mock.patch("payouts.retry.random.uniform", side_effect=lambda low, high: high):
            self.assertEqual([policy.delay_before(n) for n in (2, 3, 4)], [0.5, 1.0, 1.5])


if __name__ == "__main__":
    unittest.main()
