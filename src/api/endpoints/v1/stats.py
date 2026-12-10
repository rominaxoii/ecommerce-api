from fastapi import APIRouter

from src.api.dependencies import CurrentUser, DbConnection
from src.schemas.stats import PlatformStats
from src.services import stats as stats_service

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/platform", response_model=PlatformStats)
def platform_stats(connection: DbConnection, user: CurrentUser):
    return stats_service.get_platform_stats(connection)