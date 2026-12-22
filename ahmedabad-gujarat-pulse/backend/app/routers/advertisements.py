from typing import Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.advertisement import Advertisement
from app.models.user import User
from app.schemas.content import AdvertisementCreateRequest
from app.services.community_service import CommunityService

router = APIRouter(prefix="/advertisements", tags=["Advertisements"])


@router.get("")
def list_advertisements(
    placement: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    return CommunityService(db).list_advertisements(placement=placement)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_advertisement(
    payload: AdvertisementCreateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return CommunityService(db).create_advertisement(payload)


@router.delete("/{ad_id}")
def delete_advertisement(
    ad_id: uuid.UUID,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    ad = db.get(Advertisement, ad_id)
    if not ad:
        raise HTTPException(status_code=404, detail="Advertisement not found.")
    db.delete(ad)
    db.commit()
    return {"ok": True}
