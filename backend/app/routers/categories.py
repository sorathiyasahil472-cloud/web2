import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import require_admin
from app.database.connection import get_db
from app.models.user import User
from app.schemas.catalog import CategoryCreateRequest, CategoryUpdateRequest
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("")
def list_categories(db: Session = Depends(get_db)):
    """Return all active product categories."""
    return CatalogService(db).list_categories(include_inactive=False)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin: Create a product category."""
    return CatalogService(db).create_category(payload)


@router.put("/{category_id}")
@router.patch("/{category_id}")
def update_category(
    category_id: uuid.UUID,
    payload: CategoryUpdateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin: Update a product category."""
    return CatalogService(db).update_category(category_id, payload)


@router.delete("/{category_id}")
def delete_category(
    category_id: uuid.UUID,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Admin: Deactivate a product category."""
    return CatalogService(db).delete_category(category_id)
