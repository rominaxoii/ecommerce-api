from datetime import datetime

from pydantic import BaseModel, Field

from src.schemas.vendors import VendorSummary


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None
    price: int = Field(ge=0)
    stock: int = Field(default=0, ge=0)
    discount_percent: int = Field(default=0, ge=0, le=100)


class ProductPublic(BaseModel):
    id: int
    name: str
    description: str | None
    price: int
    stock: int
    discount_percent: int
    created_at: datetime
    vendor: VendorSummary

class ProductSummary(BaseModel):
    id: int
    name: str
    price: int
    discount_percent: int
    vendor: VendorSummary

class ProductPage(BaseModel):
    items: list[ProductSummary]
    next_cursor: str | None