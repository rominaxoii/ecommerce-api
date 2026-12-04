ALTER TABLE vendors ADD COLUMN city VARCHAR(100);

ALTER TABLE products
    ADD COLUMN rating_avg NUMERIC(3, 2) NOT NULL DEFAULT 0
        CHECK (rating_avg BETWEEN 0 AND 5),
    ADD COLUMN rating_count INTEGER NOT NULL DEFAULT 0
        CHECK (rating_count >= 0),
    ADD COLUMN sales_count INTEGER NOT NULL DEFAULT 0
        CHECK (sales_count >= 0);

CREATE TABLE orders (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users (id) ON DELETE RESTRICT,
    vendor_id BIGINT NOT NULL REFERENCES vendors (id) ON DELETE RESTRICT,
    status VARCHAR(20) NOT NULL DEFAULT 'paid'
        CHECK (status IN ('pending', 'paid', 'completed', 'cancelled')),
    total_amount BIGINT NOT NULL CHECK (total_amount >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE order_items (
    id BIGSERIAL PRIMARY KEY,
    order_id BIGINT NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    product_id BIGINT NOT NULL REFERENCES products (id) ON DELETE RESTRICT,
    product_name VARCHAR(200) NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price BIGINT NOT NULL CHECK (unit_price >= 0)
);
