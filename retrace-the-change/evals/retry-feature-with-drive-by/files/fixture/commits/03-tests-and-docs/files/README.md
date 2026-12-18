# payouts

Sends payouts to the partner bank and records whether each one went through.

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `PAYOUTS_BANK_URL` | required | Base URL of the bank's transfer API |
| `PAYOUTS_BANK_TIMEOUT` | `10` | Seconds to wait for one bank request |
| `PAYOUTS_BANK_MAX_ATTEMPTS` | `3` | Attempts per transfer when the bank has a transient error |

## Tests

    python -m unittest discover -s tests
