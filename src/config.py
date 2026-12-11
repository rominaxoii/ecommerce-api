from typing import Literal
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    redis_url: str
    secret_key: str = Field(min_length=32)
    jwt_algorithm: Literal["HS256", "HS384", "HS512"] = "HS256"
    access_token_expire_minutes: int = 60
    db_pool_timeout: float = 5.0
    db_pool_min_size: int = 2
    db_pool_max_size: int = 10
    rate_limit_enabled: bool = True

    @field_validator("secret_key")
    @classmethod
    def reject_placeholder(cls, value: str) -> str:
        if value.startswith("change_me"):
            raise ValueError("Set a real SECRET_KEY in .env")
        return value


settings = Settings()