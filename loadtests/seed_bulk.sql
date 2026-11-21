-- Adds many more products for load testing.
-- Requires the vendors created by seed.sql.
INSERT INTO products (vendor_id, name, description, price, stock, discount_percent)
SELECT v.id, 'Bulk product ' || v.id || '-' || g, 'Bulk data',
       (random() * 1000000)::bigint, 10, (random() * 30)::int
FROM vendors v, generate_series(1, 50000) AS g
WHERE v.name LIKE 'Seed Vendor %';

ANALYZE products;