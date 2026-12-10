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

def platform_summary(connection: Connection) -> dict:
    return _one(
        connection,
        f"""
        SELECT
            (SELECT count(*) FROM orders WHERE status IN {_SOLD}) AS orders_count,
            (SELECT COALESCE(sum(total_amount), 0)::bigint
               FROM orders WHERE status IN {_SOLD}) AS revenue,
            (SELECT count(DISTINCT user_id)
               FROM orders WHERE status IN {_SOLD}) AS customers_count,
            (SELECT count(*) FROM vendors WHERE is_active) AS active_vendors,
            (SELECT count(*) FROM products p JOIN vendors v ON v.id = p.vendor_id
               WHERE p.is_active AND v.is_active) AS active_products
        """,
    )

def platform_sales_by_category(connection: Connection) -> list[dict]:
    return _all(
        connection,
        f"""
        SELECT p.category_id,
               c.name,
               count(DISTINCT oi.order_id) AS orders_count,
               sum(oi.quantity)::bigint AS items_sold,
               sum(oi.quantity * oi.unit_price)::bigint AS revenue
        FROM order_items oi
        JOIN orders o ON o.id = oi.order_id
        JOIN products p ON p.id = oi.product_id
        LEFT JOIN categories c ON c.id = p.category_id
        WHERE o.status IN {_SOLD}
        GROUP BY p.category_id, c.name
        ORDER BY revenue DESC
        """,
    )

def platform_top_vendors(connection: Connection, limit: int = 5) -> list[dict]:
    return _all(
        connection,
        f"""
        SELECT v.id AS vendor_id,
               v.name,
               count(*) AS orders_count,
               sum(o.total_amount)::bigint AS revenue
        FROM orders o
        JOIN vendors v ON v.id = o.vendor_id
        WHERE o.status IN {_SOLD}
        GROUP BY v.id, v.name
        ORDER BY revenue DESC, v.id
        LIMIT %s
        """,
        (limit,),
    )