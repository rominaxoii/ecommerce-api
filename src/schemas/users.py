from datetime import datetime

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    username: str = Field(min_length=3, max_length=50)
    phone: str = Field(pattern=r"^\+?\d{10,15}$")
    password: str = Field(min_length=8, max_length=128)


class UserPublic(BaseModel):
    id: int
    first_name: str
    last_name: str
    username: str
    phone: str
    created_at: datetime