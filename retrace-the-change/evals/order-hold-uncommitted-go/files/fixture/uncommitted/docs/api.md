# Orders API

All actions take the order id in the path and answer 204 on success,
404 when the order doesn't exist and 409 when its status doesn't allow the action.

## POST /orders/{id}/ship

Moves a paid order to shipped.

## POST /orders/{id}/cancel

Cancels a pending or paid order.

## POST /orders/{id}/hold

Puts a pending or paid order on hold. Body: `{"reason": "address check"}`;
400 without a reason. Held orders can't be shipped or cancelled until released.

## POST /orders/{id}/release

Returns a held order to the status it had before the hold.
