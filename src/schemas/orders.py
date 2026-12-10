from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class OrderSummary(BaseModel):
    id: int
    vendor_id: int
    status: str
    total_amount: int
    created_at: datetime


class OrderPage(BaseModel):
    items: list[OrderSummary]
    next_cursor: str | None

class OrderItemCreate(BaseModel):
    product_id: int = Field(ge=1)
    quantity: int = Field(ge=1, le=1000)


class OrderCreate(BaseModel):
    items: list[OrderItemCreate] = Field(min_length=1, max_length=50)

    @field_validator("items")
    @classmethod
    def no_duplicate_products(cls, items: list[OrderItemCreate]) -> list[OrderItemCreate]:
        product_ids = [item.product_id for item in items]
        if len(product_ids) != len(set(product_ids)):
            raise ValueError("Each product can appear only once; raise its quantity instead")
        return items


class OrderItemPublic(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    unit_price: int


class OrderPublic(OrderSummary):
    items: list[OrderItemPublic]