ALTER TABLE products ADD COLUMN IF NOT EXISTS city VARCHAR(100);

UPDATE products p
SET city = v.city
FROM vendors v
WHERE v.id = p.vendor_id AND p.city IS DISTINCT FROM v.city;