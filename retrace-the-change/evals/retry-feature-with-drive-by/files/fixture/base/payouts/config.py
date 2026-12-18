"""Settings read from the environment."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    bank_url: str
    bank_timeout_seconds: float

    @classmethod
    def from_env(cls, env=os.environ):
        return cls(bank_url=env["PAYOUTS_BANK_URL"],
                   bank_timeout_seconds=float(env.get("PAYOUTS_BANK_TIMEOUT", "10")))
