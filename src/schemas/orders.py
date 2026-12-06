from datetime import datetime

from pydantic import BaseModel


class OrderSummary(BaseModel):
    id: int
    vendor_id: int
    status: str
    total_amount: int
    created_at: datetime


class OrderPage(BaseModel):
    items: list[OrderSummary]
    next_cursor: str | None