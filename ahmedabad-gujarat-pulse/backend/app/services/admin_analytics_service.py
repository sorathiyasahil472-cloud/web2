import uuid

from fastapi import HTTPException
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.models.article import Article, ArticleView
from app.models.business import Business
from app.models.category import Category
from app.models.event import Event
from app.models.location import Location
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.admin import AdminUserUpdateRequest
from app.utils.serializers import serialize_user


class AdminAnalyticsService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)

    def get_dashboard_stats(self) -> dict:
        total_articles = int(self.db.scalar(select(func.count(Article.id))) or 0)
        published = int(
            self.db.scalar(
                select(func.count(Article.id)).where(Article.status == "Published")
            )
            or 0
        )
        drafts = int(
            self.db.scalar(
                select(func.count(Article.id)).where(Article.status == "Draft")
            )
            or 0
        )
        pending = int(
            self.db.scalar(
                select(func.count(Article.id)).where(Article.status == "Pending Review")
            )
            or 0
        )
        total_users = int(self.db.scalar(select(func.count(User.id))) or 0)
        total_events = int(self.db.scalar(select(func.count(Event.id))) or 0)
        total_businesses = int(self.db.scalar(select(func.count(Business.id))) or 0)
        total_views = int(self.db.scalar(select(func.count(ArticleView.id))) or 0)

        most_viewed_rows = self.db.execute(
            select(
                Article.id,
                Article.slug,
                Article.title,
                func.count(ArticleView.id).label("views"),
            )
            .outerjoin(ArticleView, ArticleView.article_id == Article.id)
            .group_by(Article.id, Article.slug, Article.title)
            .order_by(desc("views"))
            .limit(5)
        ).all()

        recent_articles = self.db.scalars(
            select(Article).order_by(Article.updated_at.desc()).limit(8)
        ).all()

        return {
            "totalArticles": total_articles,
            "publishedArticles": published,
            "draftArticles": drafts,
            "pendingArticles": pending,
            "totalUsers": total_users,
            "totalEvents": total_events,
            "totalBusinesses": total_businesses,
            "totalArticleViews": total_views,
            "mostViewedArticles": [
                {
                    "id": str(r.id),
                    "slug": r.slug,
                    "title": r.title,
                    "views": int(r.views),
                }
                for r in most_viewed_rows
            ],
            "recentActivities": [
                {
                    "type": "article",
                    "slug": a.slug,
                    "title": a.title,
                    "status": a.status,
                    "updatedAt": a.updated_at.isoformat() if a.updated_at else None,
                }
                for a in recent_articles
            ],
        }

    def list_users(self, skip: int = 0, limit: int = 50) -> list:
        return [serialize_user(u) for u in self.user_repo.list_users(skip=skip, limit=limit)]

    def update_user(self, user_id: uuid.UUID, payload: AdminUserUpdateRequest) -> dict:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found.")
        if payload.is_active is not None:
            user.is_active = payload.is_active
        if payload.city is not None:
            user.city = payload.city
        if payload.role_name is not None:
            role = self.user_repo.ensure_role(payload.role_name)
            user.role_id = role.id
        self.db.commit()
        return serialize_user(self.user_repo.get_by_id(user.id))

    def get_analytics_overview(self) -> dict:
        cat_rows = self.db.execute(
            select(
                Category.name,
                func.count(Article.id).label("article_count"),
            )
            .outerjoin(Article, Article.category_id == Category.id)
            .group_by(Category.name)
            .order_by(desc("article_count"))
        ).all()

        city_rows = self.db.execute(
            select(
                Location.city_name,
                func.count(Article.id).label("article_count"),
            )
            .outerjoin(Article, Article.location_id == Location.id)
            .group_by(Location.city_name)
            .order_by(desc("article_count"))
        ).all()

        daily_views_rows = self.db.execute(
            select(
                func.date(ArticleView.viewed_at).label("day"),
                func.count(ArticleView.id).label("views"),
            )
            .group_by(func.date(ArticleView.viewed_at))
            .order_by(desc("day"))
            .limit(30)
        ).all()

        event_rows = self.db.execute(
            select(Event.event_type, func.count(Event.id).label("count"))
            .group_by(Event.event_type)
        ).all()

        return {
            "categoryPerformance": [
                {"category": r.name, "articles": int(r.article_count)} for r in cat_rows
            ],
            "cityPerformance": [
                {"city": r.city_name, "articles": int(r.article_count)} for r in city_rows
            ],
            "dailyViews": [
                {"date": str(r.day), "views": int(r.views)} for r in daily_views_rows
            ],
            "eventEngagement": [
                {"eventType": r.event_type, "count": int(r.count)} for r in event_rows
            ],
        }
