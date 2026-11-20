INSERT INTO users (first_name, last_name, username, phone, password_hash)
VALUES ('Seed', 'Owner', 'seed_owner', '09000000000', 'not-a-real-hash');

INSERT INTO vendors (user_id, name, description)
SELECT u.id, 'Seed Vendor ' || g, 'Vendor created for load testing'
FROM users u, generate_series(1, 20) AS g
WHERE u.username = 'seed_owner';

INSERT INTO products (vendor_id, name, description, price, stock, discount_percent)
SELECT v.id,
       'Product ' || v.id || '-' || g,
       'Product created for load testing',
       (random() * 1000000)::bigint,
       10,
       (random() * 30)::int
FROM vendors v, generate_series(1, 500) AS g
WHERE v.name LIKE 'Seed Vendor %';