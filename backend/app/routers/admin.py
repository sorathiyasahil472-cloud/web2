import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.database.connection import get_db
from app.models.user import User
from app.schemas.admin import (
    AdminCouponCreateRequest,
    AdminInventoryUpdateRequest,
    AdminOrderStatusUpdateRequest,
    AdminReturnUpdateRequest,
    AdminUserUpdateRequest,
)
from app.schemas.catalog import (
    BrandCreateRequest,
    BrandUpdateRequest,
    CategoryCreateRequest,
    CategoryUpdateRequest,
    ProductCreateRequest,
    ProductUpdateRequest,
)
from app.services.admin_service import AdminService
from app.services.catalog_service import CatalogService

router = APIRouter(
    prefix="/admin",
    tags=["Admin Dashboard"],
    dependencies=[Depends(require_admin)],
)


@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Admin dashboard overview metrics and recent orders."""
    return AdminService(db).get_dashboard_stats()


@router.get("/reports/sales")
def get_sales_report(db: Session = Depends(get_db)):
    """Admin revenue & order count breakdown by order status."""
    return AdminService(db).get_sales_report()


@router.get("/brands")
def admin_list_brands(db: Session = Depends(get_db)):
    """Admin: List all brands including deactivated ones."""
    return CatalogService(db).list_brands(include_inactive=True)


@router.post("/brands", status_code=status.HTTP_201_CREATED)
def admin_create_brand(payload: BrandCreateRequest, db: Session = Depends(get_db)):
    return CatalogService(db).create_brand(payload)


@router.patch("/brands/{brand_id}")
def admin_update_brand(
    brand_id: uuid.UUID, payload: BrandUpdateRequest, db: Session = Depends(get_db)
):
    return CatalogService(db).update_brand(brand_id, payload)


@router.delete("/brands/{brand_id}")
def admin_delete_brand(brand_id: uuid.UUID, db: Session = Depends(get_db)):
    return CatalogService(db).deactivate_brand(brand_id)


@router.get("/categories")
def admin_list_categories(db: Session = Depends(get_db)):
    return CatalogService(db).list_categories(include_inactive=True)


@router.post("/categories", status_code=status.HTTP_201_CREATED)
def admin_create_category(
    payload: CategoryCreateRequest, db: Session = Depends(get_db)
):
    return CatalogService(db).create_category(payload)


@router.patch("/categories/{category_id}")
def admin_update_category(
    category_id: uuid.UUID,
    payload: CategoryUpdateRequest,
    db: Session = Depends(get_db),
):
    return CatalogService(db).update_category(category_id, payload)


@router.delete("/categories/{category_id}")
def admin_delete_category(category_id: uuid.UUID, db: Session = Depends(get_db)):
    return CatalogService(db).delete_category(category_id)


@router.get("/products")
def admin_list_products(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return CatalogService(db).list_products(
        include_inactive=True, page=page, page_size=page_size
    )


@router.post("/products", status_code=status.HTTP_201_CREATED)
def admin_create_product(
    payload: ProductCreateRequest, db: Session = Depends(get_db)
):
    return CatalogService(db).create_product(payload)


@router.patch("/products/{identifier}")
def admin_update_product(
    identifier: str, payload: ProductUpdateRequest, db: Session = Depends(get_db)
):
    return CatalogService(db).update_product(identifier, payload)


@router.delete("/products/{identifier}")
def admin_delete_product(identifier: str, db: Session = Depends(get_db)):
    return CatalogService(db).delete_product(identifier)


@router.get("/inventory")
def admin_list_inventory(db: Session = Depends(get_db)):
    return AdminService(db).list_inventory()


@router.patch("/inventory/{variant_id}")
def admin_update_inventory(
    variant_id: uuid.UUID,
    payload: AdminInventoryUpdateRequest,
    db: Session = Depends(get_db),
):
    return AdminService(db).update_inventory(variant_id, payload)


@router.get("/customers")
def admin_list_customers(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    return AdminService(db).list_customers(skip=skip, limit=limit)


@router.patch("/customers/{user_id}")
def admin_update_customer(
    user_id: uuid.UUID, payload: AdminUserUpdateRequest, db: Session = Depends(get_db)
):
    return AdminService(db).update_customer(user_id, payload)


@router.get("/orders")
def admin_list_orders(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    return AdminService(db).list_orders(skip=skip, limit=limit)


@router.patch("/orders/{order_id}/status")
def admin_update_order_status(
    order_id: str,
    payload: AdminOrderStatusUpdateRequest,
    admin_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return AdminService(db).update_order_status(admin_user, order_id, payload)


@router.get("/coupons")
def admin_list_coupons(db: Session = Depends(get_db)):
    return AdminService(db).list_coupons()


@router.post("/coupons", status_code=status.HTTP_201_CREATED)
def admin_create_coupon(
    payload: AdminCouponCreateRequest, db: Session = Depends(get_db)
):
    return AdminService(db).create_coupon(payload)


@router.get("/returns")
def admin_list_returns(db: Session = Depends(get_db)):
    return AdminService(db).list_returns()


@router.patch("/returns/{return_id}")
def admin_update_return(
    return_id: uuid.UUID,
    payload: AdminReturnUpdateRequest,
    db: Session = Depends(get_db),
):
    return AdminService(db).update_return(return_id, payload)
