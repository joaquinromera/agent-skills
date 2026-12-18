// Package order holds the order lifecycle rules.
package order

import (
	"fmt"
	"time"
)

// Status is where an order is in its lifecycle.
type Status string

const (
	Pending   Status = "pending"
	Paid      Status = "paid"
	Shipped   Status = "shipped"
	Cancelled Status = "cancelled"
)

// Order is a customer order as stored in the orders table.
type Order struct {
	ID        string
	Status    Status
	UpdatedAt time.Time
}

// ErrTransition is returned when an order can't move to the requested status.
type ErrTransition struct {
	From, To Status
}

func (e ErrTransition) Error() string {
	return fmt.Sprintf("order can't go from %s to %s", e.From, e.To)
}

// MoveTo changes the order's status if the lifecycle allows it.
func (o *Order) MoveTo(to Status, now time.Time) error {
	if !CanTransition(o.Status, to) {
		return ErrTransition{From: o.Status, To: to}
	}
	o.Status = to
	o.UpdatedAt = now
	return nil
}
