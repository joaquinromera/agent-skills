package order

import (
	"testing"
	"time"
)

var now = time.Date(2026, 10, 30, 12, 0, 0, 0, time.UTC)

func TestHoldAndReleaseRestoresPreviousStatus(t *testing.T) {
	o := Order{ID: "o-1", Status: Paid}
	if err := o.Hold("address check", now); err != nil {
		t.Fatal(err)
	}
	if o.Status != OnHold || o.HeldFrom != Paid {
		t.Fatalf("after hold: status %s, held from %s", o.Status, o.HeldFrom)
	}
	if err := o.Release(now); err != nil {
		t.Fatal(err)
	}
	if o.Status != Paid || o.HoldReason != "" {
		t.Fatalf("after release: status %s, reason %q", o.Status, o.HoldReason)
	}
}

func TestShippedOrdersCannotBeHeld(t *testing.T) {
	o := Order{ID: "o-2", Status: Shipped}
	if err := o.Hold("too late", now); err == nil {
		t.Fatal("expected an error holding a shipped order")
	}
}

func TestHeldOrdersCannotShip(t *testing.T) {
	o := Order{ID: "o-3", Status: OnHold, HeldFrom: Paid}
	if err := o.MoveTo(Shipped, now); err == nil {
		t.Fatal("expected an error shipping a held order")
	}
}
