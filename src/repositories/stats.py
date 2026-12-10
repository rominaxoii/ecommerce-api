from psycopg import Connection


_SOLD = "('paid', 'completed')"


def _one(connection: Connection, query: str, params: tuple = ()) -> dict:
    with connection.cursor() as cursor:
        cursor.execute(query, params)
        return cursor.fetchone()


def _all(connection: Connection, query: str, params: tuple = ()) -> list[dict]:
    with connection.cursor() as cursor:
        cursor.execute(query, params)
        return cursor.fetchall()

def vendor_summary(connection: Connection, vendor_id: int) -> dict:
    return _one(
        connection,
        f"""
        SELECT count(*) AS orders_count,
               COALESCE(sum(total_amount), 0)::bigint AS revenue,
               count(DISTINCT user_id) AS customers_count
        FROM orders
        WHERE vendor_id = %s AND status IN {_SOLD}
        """,
        (vendor_id,),
    )

def vendor_items_sold(connection: Connection, vendor_id: int) -> int:
    row = _one(
        connection,
        f"""
        SELECT COALESCE(sum(oi.quantity), 0)::bigint AS items_sold
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        WHERE o.vendor_id = %s AND o.status IN {_SOLD}
        """,
        (vendor_id,),
    )
    return row["items_sold"]

def vendor_top_products(connection: Connection, vendor_id: int, limit: int = 5) -> list[dict]:
    return _all(
        connection,
        f"""
        SELECT oi.product_id,
               p.name,
               sum(oi.quantity)::bigint AS items_sold,
               sum(oi.quantity * oi.unit_price)::bigint AS revenue
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        JOIN products p ON p.id = oi.product_id
        WHERE o.vendor_id = %s AND o.status IN {_SOLD}
        GROUP BY oi.product_id, p.name
        ORDER BY revenue DESC, oi.product_id
        LIMIT %s
        """,
        (vendor_id, limit),
    )

def vendor_daily_sales(connection: Connection, vendor_id: int, days: int = 30) -> list[dict]:
    return _all(
        connection,
        f"""
        SELECT created_at::date AS day,
               count(*) AS orders_count,
               sum(total_amount)::bigint AS revenue
        FROM orders
        WHERE vendor_id = %s
          AND status IN {_SOLD}
          AND created_at >= now() - make_interval(days => %s)
        GROUP BY day
        ORDER BY day
        """,
        (vendor_id, days),
    )