import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.database.connection import get_db
from app.models.user import User
from app.schemas.catalog import BrandCreateRequest, BrandUpdateRequest
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/brands", tags=["Brands"])


@router.get("")
def get_all_brands(db: Session = Depends(get_db)):
    """Return all active multi-brand houses."""
    return CatalogService(db).list_brands(include_inactive=False)


@router.get("/{slug}")
def get_brand_by_slug(slug: str, db: Session = Depends(get_db)):
    """Return brand details by slug."""
    return CatalogService(db).get_brand_by_slug(slug)


@router.get("/{slug}/products")
def get_brand_products(
    slug: str,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=24, ge=1, le=100),
    sort: str = Query(default="popularity"),
    db: Session = Depends(get_db),
):
    """Return paginated products belonging to a specific brand."""
    return CatalogService(db).list_products(
        brands=[slug], page=page, page_size=page_size, sort=sort
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_brand(
    payload: BrandCreateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin: Create a new brand."""
    return CatalogService(db).create_brand(payload)


@router.put("/{brand_id}")
@router.patch("/{brand_id}")
def update_brand(
    brand_id: uuid.UUID,
    payload: BrandUpdateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin: Update brand metadata, logo, or banner URLs."""
    return CatalogService(db).update_brand(brand_id, payload)


@router.delete("/{brand_id}")
def delete_brand(
    brand_id: uuid.UUID,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin: Deactivate a brand."""
    return CatalogService(db).deactivate_brand(brand_id)
