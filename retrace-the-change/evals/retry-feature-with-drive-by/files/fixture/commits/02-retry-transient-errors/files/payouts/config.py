"""Settings read from the environment."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    bank_url: str
    bank_timeout_seconds: float
    bank_max_attempts: int = 3

    @classmethod
    def from_env(cls, env=os.environ):
        return cls(bank_url=env["PAYOUTS_BANK_URL"],
                   bank_timeout_seconds=float(env.get("PAYOUTS_BANK_TIMEOUT", "10")),
                   bank_max_attempts=int(env.get("PAYOUTS_BANK_MAX_ATTEMPTS", "3")))
