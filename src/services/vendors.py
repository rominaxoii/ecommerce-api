from psycopg import Connection
from psycopg.errors import UniqueViolation

from src.exceptions import ConflictError, NotFoundError
from src.repositories import vendors as vendors_repository
from src.schemas.vendors import VendorCreate


def create_vendor(connection: Connection, user: dict, data: VendorCreate) -> dict:
    try:
        vendor = vendors_repository.create_vendor(
            connection,
            user_id=user["id"],
            name=data.name,
            description=data.description,
            city=data.city,
        )
        connection.commit()
    except UniqueViolation as error:
        connection.rollback()
        raise ConflictError("Vendor name is already taken") from error
    return vendor


def get_vendor(connection: Connection, vendor_id: int) -> dict:
    vendor = vendors_repository.get_vendor_by_id(connection, vendor_id)
    if vendor is None or not vendor["is_active"]:
        raise NotFoundError("Vendor not found")
    return vendor