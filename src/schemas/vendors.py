from datetime import datetime

from pydantic import BaseModel, Field


class VendorCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None


class VendorPublic(BaseModel):
    id: int
    name: str
    description: str | None
    created_at: datetime


class VendorSummary(BaseModel):
    id: int
    name: str