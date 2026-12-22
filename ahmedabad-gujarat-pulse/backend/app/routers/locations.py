from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.article_service import ArticleService
from app.services.community_service import CommunityService

router = APIRouter(prefix="/locations", tags=["Locations"])


@router.get("")
@router.get("/cities")
def list_cities(db: Session = Depends(get_db)):
    return CommunityService(db).list_locations()


@router.get("/districts")
def list_districts(db: Session = Depends(get_db)):
    return CommunityService(db).list_districts()


@router.get("/{city}/articles")
def get_city_articles(
    city: str,
    lang: str = Query(default="en"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=24, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return ArticleService(db).list_articles(
        city=city, lang=lang, page=page, page_size=page_size
    )
