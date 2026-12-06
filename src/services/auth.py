from psycopg import Connection

from src.exceptions import UnauthorizedError
from src.repositories import users as users_repository
from src.utils.security import (
    DUMMY_HASH,
    create_access_token,
    decode_access_token,
    verify_password,
)


def login(connection, username, password):
    login_data = users_repository.get_login_data_by_username(connection, username)
    if login_data is None:
        verify_password(password, DUMMY_HASH)  # same cost as a real check
        raise UnauthorizedError("Incorrect username or password")
    if not verify_password(password, login_data["password_hash"]):
        raise UnauthorizedError("Incorrect username or password")
    return create_access_token(login_data["id"])


def get_user_from_token(connection: Connection, token: str) -> dict:
    user_id = decode_access_token(token)
    user = users_repository.get_user_by_id(connection, user_id) if user_id else None
    if user is None:
        raise UnauthorizedError("Invalid or expired token")
    return user