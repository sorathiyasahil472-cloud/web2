import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.user import User
from app.schemas.content import CategoryCreateRequest, CategoryUpdateRequest
from app.services.article_service import ArticleService
from app.services.community_service import CommunityService

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("")
def list_categories(db: Session = Depends(get_db)):
    return CommunityService(db).list_categories()


@router.get("/{slug}")
def get_category(slug: str, db: Session = Depends(get_db)):
    return CommunityService(db).get_category(slug)


@router.get("/{slug}/articles")
def get_category_articles(
    slug: str,
    lang: str = Query(default="en"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=24, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return ArticleService(db).list_articles(
        category=slug, lang=lang, page=page, page_size=page_size
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_category(
    payload: CategoryCreateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return CommunityService(db).create_category(payload)


@router.put("/{category_id}")
@router.patch("/{category_id}")
def update_category(
    category_id: uuid.UUID,
    payload: CategoryUpdateRequest,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return CommunityService(db).update_category(category_id, payload)


@router.delete("/{category_id}")
def delete_category(
    category_id: uuid.UUID,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return CommunityService(db).delete_category(category_id)
