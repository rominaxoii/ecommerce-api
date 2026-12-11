from psycopg import Connection

from src import cache
from src.exceptions import ForbiddenError
from src.repositories import stats as stats_repository
from src.services import vendors as vendors_service

STATS_TTL = 60  # seconds
PLATFORM_STATS_KEY = "stats:platform"


def get_vendor_stats(connection: Connection, user: dict, vendor_id: int) -> dict:
    vendor = vendors_service.get_vendor(connection, vendor_id)
    if vendor["user_id"] != user["id"]:
        raise ForbiddenError("You do not own this vendor")


    key = f"stats:vendor:{vendor_id}"
    cached = cache.get_json(key)
    if cached is not None:
        return cached


    summary = stats_repository.vendor_summary(connection, vendor_id)
    orders_count = summary["orders_count"]

    if orders_count:
        average = summary["revenue"] // orders_count
    else:
        average = 0

    stats = {
        "vendor_id": vendor_id,
        **summary,
        "items_sold": stats_repository.vendor_items_sold(connection, vendor_id),
        "average_order_value": average,
        "top_products": stats_repository.vendor_top_products(connection, vendor_id),
        "last_30_days": stats_repository.vendor_daily_sales(connection, vendor_id),
    }


    cache.set_json(key, stats, STATS_TTL)
    return stats


def get_platform_stats(connection: Connection) -> dict:
    
    cached = cache.get_json(PLATFORM_STATS_KEY)
    if cached is not None:
        return cached

    
    stats = {
        **stats_repository.platform_summary(connection),
        "sales_by_category": stats_repository.platform_sales_by_category(connection),
        "top_vendors": stats_repository.platform_top_vendors(connection),
    }

    
    cache.set_json(PLATFORM_STATS_KEY, stats, STATS_TTL)
    return stats