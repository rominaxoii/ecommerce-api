from fastapi import APIRouter, Query
from typing import Annotated, Literal

from src.api.dependencies import DbConnection, Pagination
from src.schemas.products import ProductPage, ProductPublic
from src.services import products as products_service

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=ProductPage)
@router.get("", response_model=ProductPage)
def list_products(
    connection: DbConnection,
    pagination: Pagination,
    sort: Literal["newest", "price_asc", "price_desc", "best_selling"] = "newest",
    min_price: Annotated[int | None, Query(ge=0)] = None,
    max_price: Annotated[int | None, Query(ge=0)] = None,
    min_rating: Annotated[float | None, Query(ge=0, le=5)] = None,
    city: Annotated[str | None, Query(max_length=100)] = None,
    search: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
):
    return products_service.list_products(
        connection,
        limit=pagination.limit,
        cursor=pagination.cursor,
        sort=sort,
        min_price=min_price,
        max_price=max_price,
        min_rating=min_rating,
        city=city,
        search=search,
    )


@router.get("/{product_id}", response_model=ProductPublic)
def get_product(product_id: int, connection: DbConnection):
    return products_service.get_product(connection, product_id)