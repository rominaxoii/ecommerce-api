from collections.abc import Iterator

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from src.config import settings

pool = ConnectionPool(
    settings.database_url,
    timeout=settings.db_pool_timeout,
    min_size=settings.db_pool_min_size,
    max_size=settings.db_pool_max_size,
    kwargs={"row_factory": dict_row},
    open=False,
)


def open_pool() -> None:
    pool.open(wait=True)


def close_pool() -> None:
    pool.close()


def get_connection() -> Iterator[psycopg.Connection]:
    """Borrow a connection from the pool for one request."""
    with pool.connection() as connection:
        yield connection