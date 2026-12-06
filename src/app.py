from contextlib import asynccontextmanager
import anyio.to_thread


from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.api.endpoints.v1 import auth, orders, products, users, vendors
from src.connections.postgresql import close_pool, open_pool
from src.exceptions import AppError


@asynccontextmanager
async def lifespan(app: FastAPI):
    anyio.to_thread.current_default_thread_limiter().total_tokens = 200
    open_pool()
    yield
    close_pool()


app = FastAPI(title="E-commerce API", lifespan=lifespan)


@app.exception_handler(AppError)
def handle_app_error(request: Request, error: AppError) -> JSONResponse:
    headers = {"WWW-Authenticate": "Bearer"} if error.status_code == 401 else None
    return JSONResponse(
        status_code=error.status_code,
        content={"detail": error.detail},
        headers=headers,
    )


for router in (auth.router, users.router, vendors.router, products.router, orders.router):
    app.include_router(router, prefix="/v1")