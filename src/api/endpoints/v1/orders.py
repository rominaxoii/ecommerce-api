from typing import Annotated

from fastapi import APIRouter, Query, status

from src.api.dependencies import CurrentUser, DbConnection, Pagination
from src.schemas.orders import OrderCreate, OrderPage, OrderPublic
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

@router.post("", response_model=OrderPublic, status_code=status.HTTP_201_CREATED)
def create_order(
    data: OrderCreate,
    connection: DbConnection,
    user: CurrentUser,
):
    return orders_service.create_order(connection, user, data)