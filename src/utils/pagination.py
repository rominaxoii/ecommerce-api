import base64
import json
from dataclasses import dataclass
from datetime import datetime

from src.exceptions import AppError


@dataclass(frozen=True)
class Cursor:
    sort: str
    value: int | datetime
    id: int


def encode_cursor(sort: str, value: int | datetime, row_id: int) -> str:
    if isinstance(value, datetime):
        value = value.isoformat()
    payload = json.dumps({"s": sort, "v": value, "i": row_id})
    return base64.urlsafe_b64encode(payload.encode()).decode()


def decode_cursor(raw: str) -> Cursor:
    try:
        data = json.loads(base64.urlsafe_b64decode(raw.encode()))
        sort = data["s"]
        if sort == "newest":
            value = datetime.fromisoformat(data["v"])
        else:
            value = int(data["v"])
        return Cursor(sort=sort, value=value, id=int(data["i"]))
    except (ValueError, KeyError, TypeError):
        raise AppError("Invalid cursor") from None