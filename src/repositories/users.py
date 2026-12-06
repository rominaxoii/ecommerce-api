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

def get_user_by_id(connection: Connection, user_id: int) -> dict | None:
    with connection.cursor() as cursor:
        cursor.execute(
            f"SELECT {_USER_COLUMNS} FROM users WHERE id = %s",
            (user_id,),
        )
        return cursor.fetchone()


def get_login_data_by_username(connection: Connection, username: str) -> dict | None:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT id, password_hash FROM users WHERE lower(username) = lower(%s)",
            (username,),
        )
        return cursor.fetchone()