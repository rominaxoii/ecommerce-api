from psycopg import Connection
from psycopg.errors import UniqueViolation

from src.exceptions import ConflictError
from src.repositories import users as users_repository
from src.schemas.users import UserCreate
from src.utils.security import hash_password


def register_user(connection: Connection, data: UserCreate) -> dict:
    try:
        user = users_repository.create_user(
            connection,
            first_name=data.first_name,
            last_name=data.last_name,
            username=data.username,
            phone=data.phone,
            password_hash=hash_password(data.password),
        )
        connection.commit()
    except UniqueViolation as error:
        connection.rollback()
        if "phone" in (error.diag.constraint_name or ""):
            raise ConflictError("Phone number is already registered") from error
        raise ConflictError("Username is already taken") from error
    return user