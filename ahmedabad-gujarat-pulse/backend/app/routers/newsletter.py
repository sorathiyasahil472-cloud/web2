from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.content import NewsletterSubscribeRequest
from app.services.community_service import CommunityService

router = APIRouter(prefix="/newsletter", tags=["Newsletter"])


@router.post("/subscribe", status_code=status.HTTP_201_CREATED)
def subscribe_newsletter(
    payload: NewsletterSubscribeRequest,
    db: Session = Depends(get_db),
):
    return CommunityService(db).subscribe_newsletter(payload.email)
