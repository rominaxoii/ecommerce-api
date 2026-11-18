from typing import Annotated

from fastapi import Depends
from psycopg import Connection

from src.connections.postgresql import get_connection

DbConnection = Annotated[Connection, Depends(get_connection)]