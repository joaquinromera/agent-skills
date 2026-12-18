# #131 Let ops put an order on hold

**Labels:** feature, orders

Ops sometimes needs to pause an order while they check something: an address
that looks wrong, a fraud review, a customer call. Today they cancel and
recreate the order, which loses its history.

## Acceptance criteria

- Pending or paid orders can be put on hold, with a reason.
- A held order can't be shipped.
- Releasing a hold returns the order to the status it had before.
- `POST /orders/{id}/hold` with `{"reason": "..."}` and `POST /orders/{id}/release`.
- Reporting keeps working: it groups orders by `status`.
