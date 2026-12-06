CREATE OR REPLACE FUNCTION set_product_city() RETURNS trigger AS $$
BEGIN
    SELECT city INTO NEW.city FROM vendors WHERE id = NEW.vendor_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_products_set_city
BEFORE INSERT ON products
FOR EACH ROW EXECUTE FUNCTION set_product_city();

CREATE OR REPLACE FUNCTION sync_vendor_city_to_products() RETURNS trigger AS $$
BEGIN
    UPDATE products SET city = NEW.city WHERE vendor_id = NEW.id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_vendors_sync_city
AFTER UPDATE OF city ON vendors
FOR EACH ROW WHEN (OLD.city IS DISTINCT FROM NEW.city)
EXECUTE FUNCTION sync_vendor_city_to_products();