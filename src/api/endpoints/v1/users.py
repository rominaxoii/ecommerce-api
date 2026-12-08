from fastapi import APIRouter, Request, status
from src.limiter import limiter

from src.api.dependencies import CurrentUser, DbConnection
from src.schemas.users import UserCreate, UserPublic
from src.services import users as users_service

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
@limiter.limit("3/minute")
def register(request: Request, data: UserCreate, connection: DbConnection):
    return users_service.register_user(connection, data)

@router.get("/me", response_model=UserPublic)
def get_me(current_user: CurrentUser):
    return current_user