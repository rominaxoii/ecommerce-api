from psycopg import Connection

from src.exceptions import ForbiddenError
from src.repositories import stats as stats_repository
from src.services import vendors as vendors_service


def get_vendor_stats(connection: Connection, user: dict, vendor_id: int) -> dict:
    vendor = vendors_service.get_vendor(connection, vendor_id)
    if vendor["user_id"] != user["id"]:
        raise ForbiddenError("You do not own this vendor")

    summary = stats_repository.vendor_summary(connection, vendor_id)
    orders_count = summary["orders_count"]

    if orders_count:
        average = summary["revenue"] // orders_count
    else:
        average = 0

    return {
        "vendor_id": vendor_id,
        **summary,
        "items_sold": stats_repository.vendor_items_sold(connection, vendor_id),
        "average_order_value": average,
        "top_products": stats_repository.vendor_top_products(connection, vendor_id),
        "last_30_days": stats_repository.vendor_daily_sales(connection, vendor_id),
    }

def get_platform_stats(connection: Connection) -> dict:
    return {
        **stats_repository.platform_summary(connection),
        "sales_by_category": stats_repository.platform_sales_by_category(connection),
        "top_vendors": stats_repository.platform_top_vendors(connection),
    }