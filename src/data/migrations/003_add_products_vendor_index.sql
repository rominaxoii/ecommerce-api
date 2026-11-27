CREATE INDEX idx_products_vendor_created_at_id
    ON products (vendor_id, created_at DESC, id DESC);