from fastapi import APIRouter, Response, status

from src.api.dependencies import CurrentUser, DbConnection
from src.schemas.vendors import VendorCreate, VendorPublic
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