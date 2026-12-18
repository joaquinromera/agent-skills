# Orders API

All actions take the order id in the path and answer 204 on success,
404 when the order doesn't exist and 409 when its status doesn't allow the action.

## POST /orders/{id}/ship

Moves a paid order to shipped.

## POST /orders/{id}/cancel

Cancels a pending or paid order.
