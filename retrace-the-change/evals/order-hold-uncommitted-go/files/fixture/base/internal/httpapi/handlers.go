// Package httpapi exposes order actions over HTTP.
package httpapi

import (
	"context"
	"errors"
	"net/http"
	"time"

	"example.com/orders/internal/order"
)

// Store is what the handlers need from persistence.
type Store interface {
	Get(ctx context.Context, id string) (order.Order, error)
	Save(ctx context.Context, o order.Order) error
}

// Handlers serves POST /orders/{id}/{action}.
type Handlers struct {
	Store Store
	Now   func() time.Time
}

// Routes registers the order actions on mux.
func (h Handlers) Routes(mux *http.ServeMux) {
	mux.HandleFunc("POST /orders/{id}/ship", h.move(order.Shipped))
	mux.HandleFunc("POST /orders/{id}/cancel", h.move(order.Cancelled))
}

func (h Handlers) move(to order.Status) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		o, err := h.Store.Get(r.Context(), r.PathValue("id"))
		if err != nil {
			http.Error(w, "order not found", http.StatusNotFound)
			return
		}
		if err := o.MoveTo(to, h.Now()); err != nil {
			var bad order.ErrTransition
			if errors.As(err, &bad) {
				http.Error(w, err.Error(), http.StatusConflict)
				return
			}
			http.Error(w, err.Error(), http.StatusInternalServerError)
			return
		}
		if err := h.Store.Save(r.Context(), o); err != nil {
			http.Error(w, "could not save order", http.StatusInternalServerError)
			return
		}
		w.WriteHeader(http.StatusNoContent)
	}
}
