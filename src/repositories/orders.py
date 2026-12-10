from psycopg import Connection

from src.utils.pagination import Cursor


def _escape_like(text: str) -> str:
    return text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def list_orders(
    connection: Connection,
    *,
    user_id: int,
    limit: int,
    after: Cursor | None = None,
    search: str | None = None,
) -> list[dict]:
    conditions = ["o.user_id = %s"]
    params: list = [user_id]

    if search:
        conditions.append(
            """EXISTS (
                SELECT 1 FROM order_items oi
                WHERE oi.order_id = o.id AND oi.product_name ILIKE %s
            )"""
        )
        params.append(f"%{_escape_like(search)}%")
    if after is not None:
        conditions.append("(o.created_at, o.id) < (%s, %s)")
        params.extend([after.value, after.id])
    params.append(limit)

    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            SELECT o.id, o.vendor_id, o.status, o.total_amount, o.created_at
            FROM orders o
            WHERE {" AND ".join(conditions)}
            ORDER BY o.created_at DESC, o.id DESC
            LIMIT %s
            """,
            params,
        )
        return cursor.fetchall()

def lock_products(connection: Connection, product_ids: list[int]) -> list[dict]:
    """Read the products being ordered and lock their rows until commit."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT p.id, p.vendor_id, p.name, p.price, p.discount_percent, p.stock
            FROM products p
            JOIN vendors v ON v.id = p.vendor_id
            WHERE p.id = ANY(%s) AND p.is_active AND v.is_active
            ORDER BY p.id
            FOR UPDATE OF p
            """,
            (product_ids,),
        )
        return cursor.fetchall()


def create_order(
    connection: Connection, *, user_id: int, vendor_id: int, total_amount: int
) -> dict:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO orders (user_id, vendor_id, status, total_amount)
            VALUES (%s, %s, 'paid', %s)
            RETURNING id, vendor_id, status, total_amount, created_at
            """,
            (user_id, vendor_id, total_amount),
        )
        return cursor.fetchone()


def add_order_items(connection: Connection, order_id: int, items: list[dict]) -> None:
    with connection.cursor() as cursor:
        cursor.executemany(
            """
            INSERT INTO order_items (order_id, product_id, product_name, quantity, unit_price)
            VALUES (%s, %s, %s, %s, %s)
            """,
            [
                (order_id, item["product_id"], item["product_name"],
                 item["quantity"], item["unit_price"])
                for item in items
            ],
        )


def apply_sale(connection: Connection, items: list[dict]) -> None:
    """Take the sold quantity out of stock and add it to sales_count."""
    with connection.cursor() as cursor:
        cursor.executemany(
            """
            UPDATE products
            SET stock = stock - %s,
                sales_count = sales_count + %s
            WHERE id = %s
            """,
            [(item["quantity"], item["quantity"], item["product_id"]) for item in items],
        )