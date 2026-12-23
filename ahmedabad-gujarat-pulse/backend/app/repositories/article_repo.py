from typing import List, Optional, Tuple
import uuid

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.article import Article, ArticleTranslation
from app.models.category import Category
from app.models.location import Location
from app.models.tag import ArticleTag, Tag


class ArticleRepository:
    def __init__(self, db: Session):
        self.db = db

    def _base_query(self):
        return select(Article).options(
            selectinload(Article.category),
            selectinload(Article.location),
            selectinload(Article.author).selectinload(
                __import__("app.models.user", fromlist=["User"]).User.role
            ),
            selectinload(Article.translations),
            selectinload(Article.tag_links).selectinload(ArticleTag.tag),
        )

    def get_by_identifier(self, identifier: str) -> Optional[Article]:
        stmt = self._base_query()
        parsed_uuid = None
        try:
            parsed_uuid = uuid.UUID(identifier)
        except ValueError:
            parsed_uuid = None

        if parsed_uuid:
            stmt = stmt.where(Article.id == parsed_uuid)
        else:
            stmt = stmt.where(Article.slug == identifier)
        return self.db.scalar(stmt)

    def search_articles(
        self,
        *,
        q: Optional[str] = None,
        category: Optional[str] = None,
        city: Optional[str] = None,
        sub_topic: Optional[str] = None,
        language: Optional[str] = None,
        status_filter: Optional[str] = "Published",
        is_breaking: Optional[bool] = None,
        is_featured: Optional[bool] = None,
        is_automated: Optional[bool] = None,
        sort: str = "latest",
        page: int = 1,
        page_size: int = 24,
    ) -> Tuple[List[Article], int]:
        stmt = self._base_query().join(Article.category).join(Article.location)

        if status_filter:
            stmt = stmt.where(Article.status == status_filter)

        if is_automated is not None:
            stmt = stmt.where(Article.is_automated.is_(is_automated))

        if category:
            stmt = stmt.where(
                or_(
                    func.lower(Category.name) == category.lower().strip(),
                    func.lower(Category.slug) == category.lower().strip(),
                )
            )

        if city:
            stmt = stmt.where(
                func.lower(Location.city_name) == city.lower().strip()
            )

        if sub_topic:
            stmt = stmt.where(
                func.lower(Article.sub_topic) == sub_topic.lower().strip()
            )

        if language:
            stmt = stmt.where(Article.language == language.lower().strip())

        if is_breaking is not None:
            stmt = stmt.where(Article.is_breaking.is_(is_breaking))

        if is_featured is not None:
            stmt = stmt.where(Article.is_featured.is_(is_featured))

        if q and q.strip():
            term = q.strip()
            like = f"%{term}%"
            # PostgreSQL full-text search + ILIKE multilingual translation matching
            ts_match = func.to_tsvector(
                "english",
                func.coalesce(Article.title, "")
                + " "
                + func.coalesce(Article.short_description, "")
                + " "
                + func.coalesce(Article.content, ""),
            ).op("@@")(func.plainto_tsquery("english", term))

            stmt = stmt.where(
                or_(
                    ts_match,
                    Article.title.ilike(like),
                    Article.short_description.ilike(like),
                    Category.name.ilike(like),
                    Location.city_name.ilike(like),
                    Article.translations.any(
                        or_(
                            ArticleTranslation.title.ilike(like),
                            ArticleTranslation.short_description.ilike(like),
                        )
                    ),
                    Article.tag_links.any(
                        ArticleTag.tag.has(Tag.name.ilike(like))
                    ),
                )
            )

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = int(self.db.scalar(count_stmt) or 0)

        order_col = func.coalesce(Article.published_at, Article.created_at)
        stmt = (
            stmt.order_by(asc(order_col) if sort == "oldest" else desc(order_col))
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        items = list(self.db.scalars(stmt).unique().all())
        return items, total

    def get_related(self, article: Article, limit: int = 3) -> List[Article]:
        stmt = (
            self._base_query()
            .where(
                Article.id != article.id,
                Article.status == "Published",
                or_(
                    Article.category_id == article.category_id,
                    Article.location_id == article.location_id,
                ),
            )
            .order_by(desc(func.coalesce(Article.published_at, Article.created_at)))
            .limit(limit)
        )
        return list(self.db.scalars(stmt).unique().all())
