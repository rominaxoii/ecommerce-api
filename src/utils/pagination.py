import base64
import json
from dataclasses import dataclass
from datetime import datetime

from src.exceptions import AppError


@dataclass(frozen=True)
class Cursor:
    created_at: datetime
    id: int


def encode_cursor(created_at: datetime, row_id: int) -> str:
    payload = json.dumps({"c": created_at.isoformat(), "i": row_id})
    return base64.urlsafe_b64encode(payload.encode()).decode()


def decode_cursor(value: str) -> Cursor:
    try:
        data = json.loads(base64.urlsafe_b64decode(value.encode()))
        return Cursor(created_at=datetime.fromisoformat(data["c"]), id=int(data["i"]))
    except (ValueError, KeyError, TypeError):
        raise AppError("Invalid cursor") from None