from typing import Optional
import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_content_manager
from app.models.user import User
from app.schemas.content import BusinessCreateRequest, BusinessUpdateRequest
from app.services.community_service import CommunityService

router = APIRouter(prefix="/businesses", tags=["Local Businesses"])


@router.get("")
def list_businesses(
    city: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    return CommunityService(db).list_businesses(city=city, category=category, q=q)


@router.get("/{business_id}")
def get_business(business_id: uuid.UUID, db: Session = Depends(get_db)):
    return CommunityService(db).get_business(business_id)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_business(
    payload: BusinessCreateRequest,
    _: User = Depends(require_content_manager),
    db: Session = Depends(get_db),
):
    return CommunityService(db).create_business(payload)


@router.put("/{business_id}")
@router.patch("/{business_id}")
def update_business(
    business_id: uuid.UUID,
    payload: BusinessUpdateRequest,
    _: User = Depends(require_content_manager),
    db: Session = Depends(get_db),
):
    return CommunityService(db).update_business(business_id, payload)


@router.delete("/{business_id}")
def delete_business(
    business_id: uuid.UUID,
    _: User = Depends(require_content_manager),
    db: Session = Depends(get_db),
):
    return CommunityService(db).delete_business(business_id)
