from psycopg import Connection

_VENDOR_COLUMNS = "id, user_id, name, description, is_active, created_at"


def create_vendor(
    connection: Connection,
    *,
    user_id: int,
    name: str,
    description: str | None,
) -> dict:
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            INSERT INTO vendors (user_id, name, description)
            VALUES (%s, %s, %s)
            RETURNING {_VENDOR_COLUMNS}
            """,
            (user_id, name, description),
        )
        return cursor.fetchone()


def get_vendor_by_id(connection: Connection, vendor_id: int) -> dict | None:
    with connection.cursor() as cursor:
        cursor.execute(
            f"SELECT {_VENDOR_COLUMNS} FROM vendors WHERE id = %s",
            (vendor_id,),
        )
        return cursor.fetchone()