from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from src.api.dependencies import DbConnection
from src.schemas.auth import Token
from src.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    connection: DbConnection,
):
    token = auth_service.login(connection, form.username, form.password)
    return {"access_token": token, "token_type": "bearer"}