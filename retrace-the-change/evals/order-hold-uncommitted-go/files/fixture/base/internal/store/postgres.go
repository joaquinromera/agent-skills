// Package store reads and writes orders in Postgres.
package store

import (
	"context"
	"database/sql"

	"example.com/orders/internal/order"
)

// Orders is the Postgres-backed order repository.
type Orders struct {
	DB *sql.DB
}

// Get loads one order by id.
func (s Orders) Get(ctx context.Context, id string) (order.Order, error) {
	var o order.Order
	row := s.DB.QueryRowContext(ctx, `SELECT id, status, updated_at FROM orders WHERE id = $1`, id)
	err := row.Scan(&o.ID, &o.Status, &o.UpdatedAt)
	return o, err
}

// Save writes the order's status and update time.
func (s Orders) Save(ctx context.Context, o order.Order) error {
	_, err := s.DB.ExecContext(ctx, `UPDATE orders SET status = $2, updated_at = $3 WHERE id = $1`,
		o.ID, o.Status, o.UpdatedAt)
	return err
}
