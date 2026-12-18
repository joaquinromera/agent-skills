// Package httpapi exposes order actions over HTTP.
package httpapi

import (
	"context"
	"encoding/json"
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
	mux.HandleFunc("POST /orders/{id}/hold", h.hold)
	mux.HandleFunc("POST /orders/{id}/release", h.release)
}

type holdRequest struct {
	Reason string `json:"reason"`
}

func (h Handlers) move(to order.Status) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		h.apply(w, r, func(o *order.Order) error { return o.MoveTo(to, h.Now()) })
	}
}

func (h Handlers) hold(w http.ResponseWriter, r *http.Request) {
	var req holdRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil || req.Reason == "" {
		http.Error(w, "a reason is required", http.StatusBadRequest)
		return
	}
	h.apply(w, r, func(o *order.Order) error { return o.Hold(req.Reason, h.Now()) })
}

func (h Handlers) release(w http.ResponseWriter, r *http.Request) {
	h.apply(w, r, func(o *order.Order) error { return o.Release(h.Now()) })
}

// apply loads the order, runs change on it and saves it, mapping failures to HTTP statuses.
func (h Handlers) apply(w http.ResponseWriter, r *http.Request, change func(*order.Order) error) {
	o, err := h.Store.Get(r.Context(), r.PathValue("id"))
	if err != nil {
		http.Error(w, "order not found", http.StatusNotFound)
		return
	}
	if err := change(&o); err != nil {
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
