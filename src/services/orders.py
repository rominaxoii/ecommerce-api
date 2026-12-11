from psycopg import Connection

from src.exceptions import AppError, ConflictError, NotFoundError
from src.repositories import orders as orders_repository
from src.schemas.orders import OrderCreate
from src.utils.pagination import decode_cursor, encode_cursor
from src import cache


def list_orders(
    connection: Connection,
    *,
    user_id: int,
    limit: int,
    cursor: str | None,
    search: str | None,
) -> dict:
    after = decode_cursor(cursor) if cursor else None
    if after is not None and after.sort != "newest":
        raise AppError("Invalid cursor")

    search = search.strip() if search else None

    rows = orders_repository.list_orders(
        connection,
        user_id=user_id,
        limit=limit + 1,
        after=after,
        search=search or None,
    )

    has_more = len(rows) > limit
    items = rows[:limit]
    next_cursor = (
        encode_cursor("newest", items[-1]["created_at"], items[-1]["id"])
        if has_more
        else None
    )
    return {"items": items, "next_cursor": next_cursor}

def _unit_price(product: dict) -> int:
    """Price after the product's discount, rounded down to a whole amount."""
    return product["price"] * (100 - product["discount_percent"]) // 100


def create_order(connection: Connection, user: dict, data: OrderCreate) -> dict:
    quantities = {item.product_id: item.quantity for item in data.items}

    try:
        products = orders_repository.lock_products(connection, list(quantities))

        found = {product["id"] for product in products}
        missing = sorted(set(quantities) - found)
        if missing:
            raise NotFoundError(f"Products not found: {missing}")

        vendor_ids = {product["vendor_id"] for product in products}
        if len(vendor_ids) > 1:
            raise AppError("All items in an order must come from the same vendor")

        out_of_stock = [p["id"] for p in products if p["stock"] < quantities[p["id"]]]
        if out_of_stock:
            raise ConflictError(f"Not enough stock for products: {out_of_stock}")

        items = [
            {
                "product_id": product["id"],
                "product_name": product["name"],
                "quantity": quantities[product["id"]],
                "unit_price": _unit_price(product),
            }
            for product in products
        ]
        total_amount = sum(item["quantity"] * item["unit_price"] for item in items)
    
        vendor_id = vendor_ids.pop()

        order = orders_repository.create_order(
            connection,
            user_id=user["id"],
            vendor_id=vendor_id,
            total_amount=total_amount,
        )
        orders_repository.add_order_items(connection, order["id"], items)
        orders_repository.apply_sale(connection, items)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    
    cache.delete("stats:platform", f"stats:vendor:{vendor_id}")

    return {**order, "items": items}
