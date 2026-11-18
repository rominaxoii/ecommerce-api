from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.api.endpoints.v1 import auth, products, users, vendors
from src.exceptions import AppError

app = FastAPI(title="E-commerce API")


@app.exception_handler(AppError)
def handle_app_error(request: Request, error: AppError) -> JSONResponse:
    headers = {"WWW-Authenticate": "Bearer"} if error.status_code == 401 else None
    return JSONResponse(
        status_code=error.status_code,
        content={"detail": error.detail},
        headers=headers,
    )


for router in (auth.router, users.router, vendors.router, products.router):
    app.include_router(router, prefix="/v1")