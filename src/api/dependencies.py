from typing import Annotated
from dataclasses import dataclass

from fastapi import Depends, Query
from fastapi.security import OAuth2PasswordBearer
from psycopg import Connection

from src.connections.postgresql import get_connection
from src.services import auth as auth_service

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/v1/auth/login")

DbConnection = Annotated[Connection, Depends(get_connection)]


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], connection: DbConnection
) -> dict:
    return auth_service.get_user_from_token(connection, token)


CurrentUser = Annotated[dict, Depends(get_current_user)]

@dataclass(frozen=True)
class PageParams:
    limit: int
    offset: int


def get_page_params(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PageParams:
    return PageParams(limit=page_size, offset=(page - 1) * page_size)


Pagination = Annotated[PageParams, Depends(get_page_params)]