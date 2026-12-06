CREATE INDEX IF NOT EXISTS idx_order_items_product_name_trgm
    ON order_items USING gin (product_name gin_trgm_ops);