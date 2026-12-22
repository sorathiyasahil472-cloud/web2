from typing import Optional
import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_content_manager
from app.models.user import User
from app.schemas.content import EventCreateRequest, EventUpdateRequest
from app.services.community_service import CommunityService

router = APIRouter(prefix="/events", tags=["Events"])


@router.get("")
def list_events(
    city: Optional[str] = Query(default=None),
    event_type: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    return CommunityService(db).list_events(
        city=city, event_type=event_type, category=category, q=q
    )


@router.get("/upcoming")
def list_upcoming_events(
    city: Optional[str] = Query(default=None),
    event_type: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    return CommunityService(db).list_events(
        city=city, event_type=event_type, timeframe="upcoming"
    )


@router.get("/past")
def list_past_events(
    city: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    return CommunityService(db).list_events(city=city, timeframe="past")


@router.get("/{event_id}")
def get_event(event_id: uuid.UUID, db: Session = Depends(get_db)):
    return CommunityService(db).get_event(event_id)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreateRequest,
    _: User = Depends(require_content_manager),
    db: Session = Depends(get_db),
):
    return CommunityService(db).create_event(payload)


@router.put("/{event_id}")
@router.patch("/{event_id}")
def update_event(
    event_id: uuid.UUID,
    payload: EventUpdateRequest,
    _: User = Depends(require_content_manager),
    db: Session = Depends(get_db),
):
    return CommunityService(db).update_event(event_id, payload)


@router.delete("/{event_id}")
def delete_event(
    event_id: uuid.UUID,
    _: User = Depends(require_content_manager),
    db: Session = Depends(get_db),
):
    return CommunityService(db).delete_event(event_id)
