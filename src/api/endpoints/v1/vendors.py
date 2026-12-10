from fastapi import APIRouter, Response, status
from src.schemas.stats import VendorStats
from src.services import stats as stats_service
from src.api.dependencies import CurrentUser, DbConnection, Pagination
from src.schemas.products import ProductCreate, ProductPublic, ProductPage
from src.schemas.vendors import VendorCreate, VendorPublic
from src.services import products as products_service
from src.services import vendors as vendors_service

router = APIRouter(prefix="/vendors", tags=["vendors"])


@router.post("", response_model=VendorPublic, status_code=status.HTTP_201_CREATED)
def create_vendor(
    data: VendorCreate,
    connection: DbConnection,
    current_user: CurrentUser,
    response: Response,
):
    vendor = vendors_service.create_vendor(connection, current_user, data)
    response.headers["Location"] = f"/v1/vendors/{vendor['id']}"
    return vendor


@router.get("/{vendor_id}", response_model=VendorPublic)
def get_vendor(vendor_id: int, connection: DbConnection):
    return vendors_service.get_vendor(connection, vendor_id)


@router.get("/{vendor_id}/stats", response_model=VendorStats)
def get_vendor_stats(
    vendor_id: int,
    connection: DbConnection,
    current_user: CurrentUser,
):
    return stats_service.get_vendor_stats(connection, current_user, vendor_id)


@router.get("/{vendor_id}/products", response_model=ProductPage)
def list_vendor_products(
    vendor_id: int, connection: DbConnection, pagination: Pagination
):
    return products_service.list_vendor_products(
        connection,
        vendor_id,
        limit=pagination.limit,
        cursor=pagination.cursor,
    )


@router.post(
    "/{vendor_id}/products",
    response_model=ProductPublic,
    status_code=status.HTTP_201_CREATED,
)
def create_product(
    vendor_id: int,
    data: ProductCreate,
    connection: DbConnection,
    current_user: CurrentUser,
    response: Response,
):
    product = products_service.create_product(connection, current_user, vendor_id, data)
    response.headers["Location"] = f"/v1/products/{product['id']}"
    return product