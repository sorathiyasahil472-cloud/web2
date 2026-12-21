from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.database.connection import get_db
from app.models.user import User
from app.schemas.catalog import ProductCreateRequest, ProductUpdateRequest
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("")
def list_products(
    q: Optional[str] = Query(default=None),
    brand: Optional[List[str]] = Query(default=None),
    category: Optional[str] = Query(default=None),
    min_price: Optional[Decimal] = Query(default=None, ge=0),
    max_price: Optional[Decimal] = Query(default=None, ge=0),
    size: Optional[List[str]] = Query(default=None),
    color: Optional[List[str]] = Query(default=None),
    in_stock: Optional[bool] = Query(default=None),
    featured: Optional[bool] = Query(default=None),
    new_arrival: Optional[bool] = Query(default=None),
    best_seller: Optional[bool] = Query(default=None),
    trending: Optional[bool] = Query(default=None),
    collection: Optional[str] = Query(default=None),
    sort: str = Query(default="popularity"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=24, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Search, filter, sort, and paginate catalog products."""
    return CatalogService(db).list_products(
        q=q,
        brands=brand,
        category=category,
        min_price=min_price,
        max_price=max_price,
        sizes=size,
        colors=color,
        in_stock=in_stock,
        featured=featured,
        new_arrival=new_arrival,
        best_seller=best_seller,
        trending=trending,
        collection=collection,
        sort=sort,
        page=page,
        page_size=page_size,
    )


@router.get("/featured")
def get_featured_products(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """Return paginated featured products."""
    return CatalogService(db).list_products(
        featured=True, page=page, page_size=page_size
    )


@router.get("/new-arrivals")
def get_new_arrivals(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """Return paginated new arrival products."""
    return CatalogService(db).list_products(
        new_arrival=True, sort="newest", page=page, page_size=page_size
    )


@router.get("/best-sellers")
def get_best_sellers(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """Return paginated best seller products."""
    return CatalogService(db).list_products(
        best_seller=True, sort="popularity", page=page, page_size=page_size
    )


@router.get("/{identifier}")
def get_product_by_id(identifier: str, db: Session = Depends(get_db)):
    """Return single product by UUID, code (e.g., TDV-AMR-001), SKU, or slug."""
    return CatalogService(db).get_product(identifier)


@router.get("/{identifier}/related")
def get_related_products(
    identifier: str,
    limit: int = Query(default=4, ge=1, le=12),
    db: Session = Depends(get_db),
):
    """Return related products sharing brand or category."""
    return CatalogService(db).get_related_products(identifier, limit=limit)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_product(
    payload: ProductCreateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin: Create a product with variants, SKUs, images, and inventory."""
    return CatalogService(db).create_product(payload)


@router.put("/{identifier}")
@router.patch("/{identifier}")
def update_product(
    identifier: str,
    payload: ProductUpdateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin: Update a product."""
    return CatalogService(db).update_product(identifier, payload)


@router.delete("/{identifier}")
def delete_product(
    identifier: str,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin: Archive/soft-delete a product."""
    return CatalogService(db).delete_product(identifier)
