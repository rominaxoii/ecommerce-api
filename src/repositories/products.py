from psycopg import Connection
from src.utils.pagination import Cursor

_PRODUCT_SELECT = """
    SELECT p.id, p.name, p.description, p.price, p.stock,
           p.discount_percent, p.category_id, p.created_at,
           v.id AS vendor_id, v.name AS vendor_name
    FROM products p
    JOIN vendors v ON v.id = p.vendor_id
"""
_SUMMARY_SELECT = """
    SELECT p.id, p.name, p.price, p.discount_percent, p.created_at,
           p.sales_count,
           v.id AS vendor_id, v.name AS vendor_name
    FROM products p
    JOIN vendors v ON v.id = p.vendor_id
"""

_SORTS = {
    "newest":       ("p.created_at", "DESC"),
    "price_asc":    ("p.price", "ASC"),
    "price_desc":   ("p.price", "DESC"),
    "best_selling": ("p.sales_count", "DESC"),
}

_VISIBLE = "p.is_active AND v.is_active"

def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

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
    category_id: int | None,
) -> int:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO products
                (vendor_id, name, description, price, stock, discount_percent, category_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
            """,
            (vendor_id, name, description, price, stock, discount_percent, category_id),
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


def list_products(
    connection: Connection,
    *,
    limit: int,
    sort: str = "newest",
    after: Cursor | None = None,
    vendor_id: int | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
    min_rating: float | None = None,
    city: str | None = None,
    search: str | None = None,
) -> list[dict]:
    column, direction = _SORTS[sort]  

    conditions = [_VISIBLE]
    params: list = []
    if vendor_id is not None:
        conditions.append("p.vendor_id = %s")
        params.append(vendor_id)
    if min_price is not None:
        conditions.append("p.price >= %s")
        params.append(min_price)
    if max_price is not None:
        conditions.append("p.price <= %s")
        params.append(max_price)
    if min_rating is not None:
        conditions.append("p.rating_avg >= %s")
        params.append(min_rating)
    if city is not None:
        conditions.append("p.city = %s")
        params.append(city)          
    if search:
        conditions.append("p.name ILIKE %s")
        params.append(f"%{_escape_like(search)}%")
    if after is not None:
        op = "<" if direction == "DESC" else ">"
        conditions.append(f"({column}, p.id) {op} (%s, %s)")
        params.extend([after.value, after.id])
    params.append(limit)

    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            {_SUMMARY_SELECT}
            WHERE {" AND ".join(conditions)}
            ORDER BY {column} {direction}, p.id {direction}
            LIMIT %s
            """,
            params,
        )
        return [_to_product(row) for row in cursor.fetchall()]