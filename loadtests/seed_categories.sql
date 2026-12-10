SET client_encoding = 'UTF8';

BEGIN;

INSERT INTO categories (name)
VALUES ('خوراکی'), ('پوشاک'), ('کیف و کفش'), ('صنایع دستی'), ('فرش و گلیم'), ('لوازم خانه')
ON CONFLICT (name) DO NOTHING;

UPDATE products p
SET category_id = c.id
FROM (SELECT id, row_number() OVER (ORDER BY id) - 1 AS idx FROM categories) c
WHERE c.idx = p.id % (SELECT count(*) FROM categories);

COMMIT;

VACUUM (ANALYZE) products;