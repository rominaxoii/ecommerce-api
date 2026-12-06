from psycopg import Connection

from src.exceptions import AppError
from src.repositories import orders as orders_repository
from src.utils.pagination import decode_cursor, encode_cursor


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