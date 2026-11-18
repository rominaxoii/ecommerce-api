from psycopg import Connection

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


def list_products(connection: Connection, *, limit: int, offset: int) -> list[dict]:
    return products_repository.list_products(connection, limit=limit, offset=offset)


def list_vendor_products(
    connection: Connection, vendor_id: int, *, limit: int, offset: int
) -> list[dict]:
    vendors_service.get_vendor(connection, vendor_id)
    return products_repository.list_products_by_vendor(
        connection, vendor_id, limit=limit, offset=offset
    )