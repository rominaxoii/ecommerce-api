from contextlib import asynccontextmanager

from psycopg import DataError
import anyio.to_thread
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from psycopg_pool import PoolTimeout
from slowapi.errors import RateLimitExceeded

from src.api.endpoints.v1 import auth, orders, products, stats, users, vendors
from src.connections.postgresql import close_pool, open_pool
from src.connections.redis import close_redis
from src.exceptions import AppError
from src.limiter import limiter


@asynccontextmanager
async def lifespan(app: FastAPI):
    anyio.to_thread.current_default_thread_limiter().total_tokens = 40
    open_pool()
    yield
    close_pool()
    close_redis()


app = FastAPI(title="E-commerce API", lifespan=lifespan)


@app.exception_handler(AppError)
def handle_app_error(request: Request, error: AppError) -> JSONResponse:
    headers = {"WWW-Authenticate": "Bearer"} if error.status_code == 401 else None
    return JSONResponse(
        status_code=error.status_code,
        content={"detail": error.detail},
        headers=headers,
    )


@app.exception_handler(PoolTimeout)
def handle_pool_timeout(request: Request, error: PoolTimeout) -> JSONResponse:
    return JSONResponse(status_code=503, content={"detail": "Server is busy, try again"})

@app.exception_handler(DataError)
def handle_data_error(request: Request, error: DataError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": "Invalid input"})

app.state.limiter = limiter
@app.exception_handler(RateLimitExceeded)
def handle_rate_limit(request: Request, error: RateLimitExceeded) -> JSONResponse:
    return JSONResponse(
        status_code=429,
        content={"detail": "Too many requests, try again later"},
        headers={"Retry-After": "60"},
    )
for router in (auth.router, users.router, vendors.router, products.router, orders.router, stats.router):
    app.include_router(router, prefix="/v1")