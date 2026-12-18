"""Daily totals for the finance team."""
from collections import defaultdict

from payouts.models import TransferStatus


def daily_totals(transfers):
    """Sum of sent amounts per currency, in units."""
    totals = defaultdict(int)
    for transfer in transfers:
        if transfer.status is TransferStatus.SENT:
            totals[transfer.currency] += transfer.amount_cents
    return {currency: round(cents / 100, 2) for currency, cents in totals.items()}
