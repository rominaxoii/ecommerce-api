from collections.abc import Iterator

import psycopg
from psycopg.rows import dict_row

from src.config import settings


def get_connection() -> Iterator[psycopg.Connection]:
    connection = psycopg.connect(settings.database_url, row_factory=dict_row)
    try:
        yield connection
    finally:
        connection.close()