from psycopg import Connection

_USER_COLUMNS = "id, first_name, last_name, username, phone, created_at"


def create_user(
    connection: Connection,
    *,
    first_name: str,
    last_name: str,
    username: str,
    phone: str,
    password_hash: str,
) -> dict:
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            INSERT INTO users (first_name, last_name, username, phone, password_hash)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING {_USER_COLUMNS}
            """,
            (first_name, last_name, username, phone, password_hash),
        )
        return cursor.fetchone()