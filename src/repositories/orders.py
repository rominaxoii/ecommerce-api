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