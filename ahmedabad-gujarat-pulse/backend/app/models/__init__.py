"""SQLAlchemy 2.0 ORM models for Ahmedabad & Gujarat Pulse."""

from app.models.advertisement import Advertisement
from app.models.article import Article, ArticleTranslation, ArticleView
from app.models.automation import (
    AutomatedFetchJob,
    AutomationSetting,
    ImportedArticle,
    NewsApprovalHistory,
    NewsPublicationHistory,
    NewsSource,
    NewsSourceAttribution,
)
from app.models.bookmark import Bookmark
from app.models.business import Business
from app.models.category import Category
from app.models.event import Event
from app.models.location import Location
from app.models.media import Media, NewsletterSubscriber
from app.models.notification import Notification
from app.models.role import Role
from app.models.tag import ArticleTag, Tag
from app.models.user import User

__all__ = [
    "Role",
    "User",
    "Category",
    "Location",
    "Tag",
    "ArticleTag",
    "Article",
    "ArticleTranslation",
    "ArticleView",
    "Event",
    "Business",
    "Bookmark",
    "Notification",
    "Advertisement",
    "Media",
    "NewsletterSubscriber",
]
