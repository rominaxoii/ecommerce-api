from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str
    secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    db_pool_timeout: float = 5.0
    db_pool_min_size: int = 2
    db_pool_max_size: int = 10


settings = Settings()