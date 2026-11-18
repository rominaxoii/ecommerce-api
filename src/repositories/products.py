from psycopg import Connection

_PRODUCT_SELECT = """
    SELECT p.id, p.name, p.description, p.price, p.stock,
           p.discount_percent, p.created_at,
           v.id AS vendor_id, v.name AS vendor_name
    FROM products p
    JOIN vendors v ON v.id = p.vendor_id
"""

_VISIBLE = "p.is_active AND v.is_active"


def _to_product(row: dict) -> dict:
    product = dict(row)
    product["vendor"] = {
        "id": product.pop("vendor_id"),
        "name": product.pop("vendor_name"),
    }
    return product


def create_product(
    connection: Connection,
    *,
    vendor_id: int,
    name: str,
    description: str | None,
    price: int,
    stock: int,
    discount_percent: int,
) -> int:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO products
                (vendor_id, name, description, price, stock, discount_percent)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (vendor_id, name, description, price, stock, discount_percent),
        )
        return cursor.fetchone()["id"]


def get_product_by_id(connection: Connection, product_id: int) -> dict | None:
    with connection.cursor() as cursor:
        cursor.execute(
            f"{_PRODUCT_SELECT} WHERE p.id = %s AND {_VISIBLE}",
            (product_id,),
        )
        row = cursor.fetchone()
    return _to_product(row) if row else None


def list_products(connection: Connection, *, limit: int, offset: int) -> list[dict]:
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            {_PRODUCT_SELECT}
            WHERE {_VISIBLE}
            ORDER BY p.created_at DESC, p.id DESC
            LIMIT %s OFFSET %s
            """,
            (limit, offset),
        )
        return [_to_product(row) for row in cursor.fetchall()]


def list_products_by_vendor(
    connection: Connection, vendor_id: int, *, limit: int, offset: int
) -> list[dict]:
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            {_PRODUCT_SELECT}
            WHERE p.vendor_id = %s AND {_VISIBLE}
            ORDER BY p.created_at DESC, p.id DESC
            LIMIT %s OFFSET %s
            """,
            (vendor_id, limit, offset),
        )
        return [_to_product(row) for row in cursor.fetchall()]