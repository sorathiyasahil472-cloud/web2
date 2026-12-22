from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.user import User
from app.services.admin_analytics_service import AdminAnalyticsService

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
    dependencies=[Depends(require_admin)],
)


@router.get("/overview")
def get_analytics_overview(db: Session = Depends(get_db)):
    return AdminAnalyticsService(db).get_analytics_overview()


@router.get("/popular-articles")
def get_popular_articles(db: Session = Depends(get_db)):
    return AdminAnalyticsService(db).get_dashboard_stats()["mostViewedArticles"]
