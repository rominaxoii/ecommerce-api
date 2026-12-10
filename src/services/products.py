from psycopg import Connection
from psycopg.errors import ForeignKeyViolation

from src.utils.pagination import decode_cursor, encode_cursor
from src.exceptions import AppError, ForbiddenError, NotFoundError
from src.repositories import products as products_repository
from src.schemas.products import ProductCreate
from src.services import vendors as vendors_service

_CURSOR_FIELD = {
    "newest": "created_at",
    "price_asc": "price",
    "price_desc": "price",
    "best_selling": "sales_count",
}

def create_product(
    connection: Connection, user: dict, vendor_id: int, data: ProductCreate
) -> dict:
    vendor = vendors_service.get_vendor(connection, vendor_id)
    if vendor["user_id"] != user["id"]:
        raise ForbiddenError("You do not own this vendor")

    try:
        product_id = products_repository.create_product(
            connection,
            vendor_id=vendor_id,
            name=data.name,
            description=data.description,
            price=data.price,
            stock=data.stock,
            discount_percent=data.discount_percent,
            category_id=data.category_id,
        )
        connection.commit()
    except ForeignKeyViolation as error:
        connection.rollback()
        raise NotFoundError("Category not found") from error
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
    sort: str = "newest",
    vendor_id: int | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
    min_rating: float | None = None,
    city: str | None = None,
    search: str | None = None,
) -> dict:
    if min_price is not None and max_price is not None and min_price > max_price:
        raise AppError("min_price cannot be greater than max_price")

    after = decode_cursor(cursor) if cursor else None
    if after is not None and after.sort != sort:
        raise AppError("Cursor does not match the requested sort")

    search = search.strip() if search else None

    rows = products_repository.list_products(
        connection,
        limit=limit + 1,
        sort=sort,
        after=after,
        vendor_id=vendor_id,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        city=city,
        search=search or None,
    )
    items = rows[:limit]
    next_cursor = None
    if len(rows) > limit:
        last = items[-1]
        next_cursor = encode_cursor(sort, last[_CURSOR_FIELD[sort]], last["id"])
    return {"items": items, "next_cursor": next_cursor}



def list_products(
    connection: Connection,
    *,
    limit: int,
    cursor: str | None,
    sort: str = "newest",
    min_price: int | None = None,
    max_price: int | None = None,
    min_rating: float | None = None,
    city: str | None = None,
    search: str | None = None,
) -> dict:
    return _get_page(
        connection,
        limit=limit,
        cursor=cursor,
        sort=sort,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        city=city,
        search=search,
    )


def list_vendor_products(
    connection: Connection, vendor_id: int, *, limit: int, cursor: str | None
) -> dict:
    vendors_service.get_vendor(connection, vendor_id)
    return _get_page(connection, limit=limit, cursor=cursor, vendor_id=vendor_id)