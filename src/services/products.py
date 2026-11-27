from psycopg import Connection

from src.utils.pagination import decode_cursor, encode_cursor
from src.exceptions import ForbiddenError, NotFoundError
from src.repositories import products as products_repository
from src.schemas.products import ProductCreate
from src.services import vendors as vendors_service


def create_product(
    connection: Connection, user: dict, vendor_id: int, data: ProductCreate
) -> dict:
    vendor = vendors_service.get_vendor(connection, vendor_id)
    if vendor["user_id"] != user["id"]:
        raise ForbiddenError("You do not own this vendor")

    product_id = products_repository.create_product(
        connection,
        vendor_id=vendor_id,
        name=data.name,
        description=data.description,
        price=data.price,
        stock=data.stock,
        discount_percent=data.discount_percent,
    )
    connection.commit()
    return products_repository.get_product_by_id(connection, product_id)


def get_product(connection: Connection, product_id: int) -> dict:
    product = products_repository.get_product_by_id(connection, product_id)
    if product is None:
        raise NotFoundError("Product not found")
    return product


def _get_page(
    connection: Connection,
    *,
    limit: int,
    cursor: str | None,
    vendor_id: int | None = None,
) -> dict:
    after = decode_cursor(cursor) if cursor else None
    # Read one extra row to know whether another page exists, without COUNT(*).
    rows = products_repository.list_products(
        connection, limit=limit + 1, after=after, vendor_id=vendor_id
    )
    items = rows[:limit]
    next_cursor = None
    if len(rows) > limit:
        last = items[-1]
        next_cursor = encode_cursor(last["created_at"], last["id"])
    return {"items": items, "next_cursor": next_cursor}


def list_products(connection: Connection, *, limit: int, cursor: str | None) -> dict:
    return _get_page(connection, limit=limit, cursor=cursor)


def list_vendor_products(
    connection: Connection, vendor_id: int, *, limit: int, cursor: str | None
) -> dict:
    vendors_service.get_vendor(connection, vendor_id)
    return _get_page(connection, limit=limit, cursor=cursor, vendor_id=vendor_id)