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
	OnHold    Status = "on_hold"
)

// Order is a customer order as stored in the orders table.
type Order struct {
	ID         string
	Status     Status
	HoldReason string
	HeldFrom   Status
	UpdatedAt  time.Time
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

// Hold parks a pending or paid order until someone releases it.
func (o *Order) Hold(reason string, now time.Time) error {
	from := o.Status
	if err := o.MoveTo(OnHold, now); err != nil {
		return err
	}
	o.HeldFrom = from
	o.HoldReason = reason
	return nil
}

// Release puts a held order back in the status it had before Hold.
func (o *Order) Release(now time.Time) error {
	if err := o.MoveTo(o.HeldFrom, now); err != nil {
		return err
	}
	o.HeldFrom = ""
	o.HoldReason = ""
	return nil
}
