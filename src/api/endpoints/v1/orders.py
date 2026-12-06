from typing import Annotated

from fastapi import APIRouter, Query

from src.api.dependencies import CurrentUser, DbConnection, Pagination
from src.schemas.orders import OrderPage
from src.services import orders as orders_service

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("", response_model=OrderPage)
def list_orders(
    connection: DbConnection,
    user: CurrentUser,
    pagination: Pagination,
    search: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
):
    return orders_service.list_orders(
        connection,
        user_id=user["id"],
        limit=pagination.limit,
        cursor=pagination.cursor,
        search=search,
    )