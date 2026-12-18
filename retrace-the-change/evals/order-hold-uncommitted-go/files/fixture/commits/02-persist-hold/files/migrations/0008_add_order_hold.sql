ALTER TABLE orders
    ADD COLUMN hold_reason text,
    ADD COLUMN held_from   text;

ALTER TABLE orders DROP CONSTRAINT orders_status_check;
ALTER TABLE orders ADD CONSTRAINT orders_status_check
    CHECK (status IN ('pending', 'paid', 'shipped', 'cancelled', 'on_hold'));
