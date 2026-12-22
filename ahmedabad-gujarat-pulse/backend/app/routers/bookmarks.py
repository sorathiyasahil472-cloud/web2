from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.content import BookmarkRequest
from app.services.community_service import CommunityService

router = APIRouter(prefix="/bookmarks", tags=["Bookmarks"])


@router.get("")
def get_bookmarks(
    lang: str = Query(default="en"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CommunityService(db).list_bookmarks(current_user, lang=lang)


@router.post("", status_code=status.HTTP_201_CREATED)
def add_bookmark(
    payload: BookmarkRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CommunityService(db).add_bookmark(current_user, payload.article_id)


@router.delete("/{article_id}")
def remove_bookmark(
    article_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CommunityService(db).remove_bookmark(current_user, article_id)
