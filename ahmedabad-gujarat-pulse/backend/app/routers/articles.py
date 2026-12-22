from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import (
    get_optional_user,
    require_admin,
    require_editor,
    require_editorial_writer,
)
from app.models.user import User
from app.schemas.content import (
    ArticleCreateRequest,
    ArticleScheduleRequest,
    ArticleUpdateRequest,
)
from app.services.article_service import ArticleService

router = APIRouter(prefix="/articles", tags=["News & Articles"])


@router.get("")
def list_articles(
    q: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    city: Optional[str] = Query(default=None),
    sub_topic: Optional[str] = Query(default=None),
    language: Optional[str] = Query(default=None),
    lang: str = Query(default="en"),
    is_breaking: Optional[bool] = Query(default=None),
    is_featured: Optional[bool] = Query(default=None),
    sort: str = Query(default="latest"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return ArticleService(db).list_articles(
        q=q,
        category=category,
        city=city,
        sub_topic=sub_topic,
        language=language,
        lang=lang,
        status_filter="Published",
        is_breaking=is_breaking,
        is_featured=is_featured,
        sort=sort,
        page=page,
        page_size=page_size,
    )


@router.get("/search")
def search_articles(
    q: str = Query(default=""),
    category: Optional[str] = Query(default=None),
    city: Optional[str] = Query(default=None),
    language: Optional[str] = Query(default=None),
    lang: str = Query(default="en"),
    sort: str = Query(default="latest"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=24, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return ArticleService(db).list_articles(
        q=q,
        category=category,
        city=city,
        language=language,
        lang=lang,
        sort=sort,
        page=page,
        page_size=page_size,
    )


@router.get("/latest")
def get_latest_news(
    lang: str = Query(default="en"),
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    return ArticleService(db).list_articles(lang=lang, sort="latest", page=1, page_size=limit)


@router.get("/featured")
def get_featured_news(
    lang: str = Query(default="en"),
    limit: int = Query(default=6, ge=1, le=30),
    db: Session = Depends(get_db),
):
    return ArticleService(db).list_articles(
        is_featured=True, lang=lang, sort="latest", page=1, page_size=limit
    )


@router.get("/breaking")
def get_breaking_news(
    lang: str = Query(default="en"),
    limit: int = Query(default=10, ge=1, le=30),
    db: Session = Depends(get_db),
):
    return ArticleService(db).list_articles(
        is_breaking=True, lang=lang, sort="latest", page=1, page_size=limit
    )


@router.get("/by-category/{slug}")
def get_by_category(
    slug: str,
    lang: str = Query(default="en"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=24, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return ArticleService(db).list_articles(
        category=slug, lang=lang, page=page, page_size=page_size
    )


@router.get("/by-city/{city}")
def get_by_city(
    city: str,
    lang: str = Query(default="en"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=24, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return ArticleService(db).list_articles(
        city=city, lang=lang, page=page, page_size=page_size
    )


@router.get("/by-language/{language}")
def get_by_language(
    language: str,
    lang: str = Query(default="en"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=24, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return ArticleService(db).list_articles(
        language=language, lang=lang, page=page, page_size=page_size
    )


@router.get("/by-slug/{slug}")
def get_by_slug(
    slug: str,
    lang: str = Query(default="en"),
    viewer: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    return ArticleService(db).get_article(slug, lang=lang, viewer=viewer, record_view=True)


@router.get("/{identifier}")
def get_article_by_id_or_slug(
    identifier: str,
    lang: str = Query(default="en"),
    viewer: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    return ArticleService(db).get_article(
        identifier, lang=lang, viewer=viewer, record_view=True
    )


@router.get("/{identifier}/related")
def get_related_articles(
    identifier: str,
    lang: str = Query(default="en"),
    limit: int = Query(default=3, ge=1, le=12),
    db: Session = Depends(get_db),
):
    return ArticleService(db).get_related(identifier, lang=lang, limit=limit)


@router.post("", status_code=status.HTTP_201_CREATED)
def create_article(
    payload: ArticleCreateRequest,
    author: User = Depends(require_editorial_writer),
    db: Session = Depends(get_db),
):
    return ArticleService(db).create_article(author, payload)


@router.put("/{identifier}")
@router.patch("/{identifier}")
def update_article(
    identifier: str,
    payload: ArticleUpdateRequest,
    actor: User = Depends(require_editorial_writer),
    db: Session = Depends(get_db),
):
    return ArticleService(db).update_article(actor, identifier, payload)


@router.post("/{identifier}/publish")
def publish_article(
    identifier: str,
    actor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return ArticleService(db).transition_status(actor, identifier, "Published")


@router.post("/{identifier}/unpublish")
def unpublish_article(
    identifier: str,
    actor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return ArticleService(db).transition_status(actor, identifier, "Draft")


@router.post("/{identifier}/archive")
def archive_article(
    identifier: str,
    actor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return ArticleService(db).transition_status(actor, identifier, "Archived")


@router.post("/{identifier}/schedule")
def schedule_article(
    identifier: str,
    payload: ArticleScheduleRequest,
    actor: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return ArticleService(db).transition_status(
        actor, identifier, "Scheduled", scheduled_for=payload.scheduled_for
    )


@router.patch("/{identifier}/breaking")
def mark_breaking(
    identifier: str,
    is_breaking: bool = Query(default=True),
    _: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return ArticleService(db).toggle_flag(identifier, is_breaking=is_breaking)


@router.patch("/{identifier}/featured")
def mark_featured(
    identifier: str,
    is_featured: bool = Query(default=True),
    _: User = Depends(require_editor),
    db: Session = Depends(get_db),
):
    return ArticleService(db).toggle_flag(identifier, is_featured=is_featured)


@router.delete("/{identifier}")
def delete_article(
    identifier: str,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    return ArticleService(db).delete_article(identifier)
