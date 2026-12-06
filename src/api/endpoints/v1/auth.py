from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.security import OAuth2PasswordRequestForm

from src.api.dependencies import DbConnection
from src.limiter import limiter
from src.schemas.auth import Token
from src.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
def login(
    request: Request,  # slowapi needs this parameter
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    connection: DbConnection,
):
    token = auth_service.login(connection, form.username, form.password)
    return {"access_token": token, "token_type": "bearer"}