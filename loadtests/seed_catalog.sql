-- Seed data for testing filters, search and orders.
-- Requires seed.sql (the "Seed Vendor" rows and seed_owner) and migration 005.
-- Run once. Everything except VACUUM runs in one transaction, so a failure leaves no partial data.
SET client_encoding = 'UTF8';
\timing on

BEGIN;

-- 1) More vendors: a few big ones (seed.sql) and many small ones.
INSERT INTO vendors (user_id, name, description)
SELECT u.id, 'Small Vendor ' || g, 'Small vendor for load testing'
FROM users u, generate_series(1, 480) AS g
WHERE u.username = 'seed_owner';

UPDATE vendors
SET city = (ARRAY['تهران', 'اصفهان', 'شیراز', 'مشهد', 'تبریز', 'قم', 'کرج', 'اهواز'])[1 + (id % 8)]
WHERE name LIKE 'Seed Vendor %' OR name LIKE 'Small Vendor %';

INSERT INTO products (vendor_id, name, description, price, stock, discount_percent)
SELECT v.id, 'tmp', 'Product created for load testing',
       (random() * 1000000)::bigint, 10, (random() * 30)::int
FROM vendors v, generate_series(1, 500) AS g
WHERE v.name LIKE 'Small Vendor %';

-- 2) Realistic names, ratings (one UPDATE for all rows).
UPDATE products
SET name = (ARRAY['عسل', 'زعفران', 'پسته', 'چای', 'برنج', 'کفش', 'کیف', 'فرش', 'سفال', 'نبات', 'خرما', 'گلیم'])[1 + (id % 12)]
           || ' '
           || (ARRAY['طبیعی', 'ممتاز', 'دست‌ساز', 'ارگانیک', 'صادراتی', 'اصل', 'درجه یک'])[1 + (id % 7)]
           || ' شماره ' || id,
    rating_count = (random() * 200)::int,
    rating_avg = round((1 + random() * 4)::numeric, 2);

UPDATE products SET rating_avg = 0 WHERE rating_count = 0;

-- 3) Buyers.
INSERT INTO users (first_name, last_name, username, phone, password_hash)
SELECT 'Buyer', g::text, 'buyer_' || g, '0990' || lpad(g::text, 7, '0'), 'not-a-real-hash'
FROM generate_series(1, 2000) AS g;

-- 4) Orders. The first product of each order is skewed towards low ids
--    (a few best sellers), the others are neighbours from the same vendor.
CREATE TEMP TABLE draft AS
SELECT g AS n,
       b.ids[1 + floor(random() * cardinality(b.ids))::int] AS user_id,
       1 + floor((SELECT max(id) FROM products) * power(random(), 2))::bigint AS pid
FROM generate_series(1, 300000) AS g,
     (SELECT array_agg(id) AS ids FROM users WHERE username LIKE 'buyer\_%') AS b;

INSERT INTO orders (id, user_id, vendor_id, status, total_amount, created_at)
SELECT d.n, d.user_id, p.vendor_id,
       (ARRAY['paid', 'completed', 'completed', 'cancelled'])[1 + (d.n % 4)],
       0,
       now() - random() * interval '365 days'
FROM draft d JOIN products p ON p.id = d.pid;

SELECT setval('orders_id_seq', (SELECT max(id) FROM orders));

-- random() sits in the sub-select so it is evaluated once per (order, k) row.
INSERT INTO order_items (order_id, product_id, product_name, quantity, unit_price)
SELECT x.n, p2.id, p2.name, 1 + (random() * 2)::int, p2.price
FROM (
    SELECT d.n, d.pid, k, random() AS r
    FROM draft d
    CROSS JOIN generate_series(0, 2) AS k
) x
JOIN orders o ON o.id = x.n
JOIN products p2 ON p2.id = x.pid + x.k AND p2.vendor_id = o.vendor_id
WHERE x.k = 0 OR x.r < 0.5;

UPDATE orders o
SET total_amount = s.total
FROM (SELECT order_id, sum(quantity * unit_price) AS total
      FROM order_items GROUP BY order_id) s
WHERE s.order_id = o.id;

-- 5) sales_count from real order items (this is also the query a periodic job would run).
UPDATE products p
SET sales_count = s.units
FROM (SELECT product_id, sum(quantity)::int AS units
      FROM order_items GROUP BY product_id) s
WHERE s.product_id = p.id;

DROP TABLE draft;

COMMIT;

VACUUM (ANALYZE) vendors;
VACUUM (ANALYZE) products;
VACUUM (ANALYZE) orders;
VACUUM (ANALYZE) order_items;
