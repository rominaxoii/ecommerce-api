from fastapi import APIRouter

from src.api.dependencies import DbConnection, Pagination
from src.schemas.products import ProductPage, ProductPublic
from src.services import products as products_service

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=ProductPage)
def list_products(connection: DbConnection, pagination: Pagination):
    return products_service.list_products(
        connection, limit=pagination.limit, cursor=pagination.cursor
    )


@router.get("/{product_id}", response_model=ProductPublic)
def get_product(product_id: int, connection: DbConnection):
    return products_service.get_product(connection, product_id)