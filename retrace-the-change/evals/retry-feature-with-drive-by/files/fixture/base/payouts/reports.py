"""Daily totals for the finance team."""
from collections import defaultdict

from payouts.models import TransferStatus


def daily_totals(transfers):
    """Sum of sent amounts per currency, in whole units, rounded half up."""
    totals = defaultdict(int)
    for transfer in transfers:
        if transfer.status is TransferStatus.SENT:
            totals[transfer.currency] += transfer.amount_cents
    return {currency: (cents + 50) // 100 for currency, cents in totals.items()}
