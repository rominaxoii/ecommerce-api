from datetime import date

from pydantic import BaseModel


class TopProduct(BaseModel):
    product_id: int
    name: str
    items_sold: int   
    revenue: int     


class DailySales(BaseModel):
    day: date
    orders_count: int
    revenue: int


class VendorStats(BaseModel):
    vendor_id: int
    orders_count: int
    revenue: int
    customers_count: int
    items_sold: int
    average_order_value: int
    top_products: list[TopProduct]
    last_30_days: list[DailySales]