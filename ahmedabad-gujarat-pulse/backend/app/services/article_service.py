from datetime import datetime, timezone
import re
from typing import List, Optional
import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.article import Article, ArticleTranslation, ArticleView
from app.models.automation import NewsApprovalHistory, NewsPublicationHistory, NewsSourceAttribution
from app.models.notification import Notification
from app.models.tag import ArticleTag, Tag
from app.models.user import User
from app.repositories.article_repo import ArticleRepository
from app.repositories.community_repo import CommunityRepository
from app.schemas.content import ArticleCreateRequest, ArticleUpdateRequest
from app.utils.pagination import build_pagination
from app.utils.serializers import serialize_article


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower().strip()).strip("-")
    return slug or uuid.uuid4().hex[:8]


class ArticleService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = ArticleRepository(db)
        self.community_repo = CommunityRepository(db)

    def list_articles(
        self,
        *,
        q: Optional[str] = None,
        category: Optional[str] = None,
        city: Optional[str] = None,
        sub_topic: Optional[str] = None,
        language: Optional[str] = None,
        lang: str = "en",
        status_filter: Optional[str] = "Published",
        is_breaking: Optional[bool] = None,
        is_featured: Optional[bool] = None,
        is_automated: Optional[bool] = None,
        sort: str = "latest",
        page: int = 1,
        page_size: int = 24,
    ) -> dict:
        items, total = self.repo.search_articles(
            q=q,
            category=category,
            city=city,
            sub_topic=sub_topic,
            language=language,
            status_filter=status_filter,
            is_breaking=is_breaking,
            is_featured=is_featured,
            is_automated=is_automated,
            sort=sort,
            page=page,
            page_size=page_size,
        )
        serialized = [serialize_article(a, lang=lang) for a in items]
        return build_pagination(serialized, total, page, page_size)

    def get_article(
        self,
        identifier: str,
        *,
        lang: str = "en",
        viewer: Optional[User] = None,
        record_view: bool = True,
    ) -> dict:
        article = self.repo.get_by_identifier(identifier)
        if not article:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Article not found."
            )
        if record_view and article.status == "Published":
            self.db.add(
                ArticleView(
                    article_id=article.id,
                    user_id=viewer.id if viewer else None,
                    viewed_at=datetime.now(timezone.utc),
                )
            )
            self.db.commit()
        return serialize_article(article, lang=lang)

    def get_related(self, identifier: str, lang: str = "en", limit: int = 3) -> List[dict]:
        article = self.repo.get_by_identifier(identifier)
        if not article:
            raise HTTPException(status_code=404, detail="Article not found.")
        return [
            serialize_article(a, lang=lang)
            for a in self.repo.get_related(article, limit=limit)
        ]

    def create_article(self, author: User, payload: ArticleCreateRequest) -> dict:
        role_name = author.role.role_name if author.role else "Reader"
        desired_status = payload.status
        if role_name == "Journalist" and desired_status not in ("Draft", "Pending Review"):
            desired_status = "Pending Review"

        cat = self.community_repo.get_category_by_id(uuid.UUID(payload.category_id))
        if not cat:
            raise HTTPException(status_code=404, detail="Category not found.")

        loc = self.db.get(
            __import__("app.models.location", fromlist=["Location"]).Location,
            uuid.UUID(payload.location_id),
        )
        if not loc:
            raise HTTPException(status_code=404, detail="Location not found.")

        slug = _slugify(payload.slug or payload.title)
        if self.repo.get_by_identifier(slug):
            slug = f"{slug}-{uuid.uuid4().hex[:6]}"

        published_at = payload.published_at or (
            datetime.now(timezone.utc) if desired_status == "Published" else None
        )

        article = Article(
            title=payload.title.strip(),
            slug=slug,
            short_description=payload.short_description.strip(),
            content=payload.content,
            featured_image=payload.featured_image,
            image_caption=payload.image_caption,
            sub_topic=payload.sub_topic or None,
            reading_time=payload.reading_time,
            hero_rank=payload.hero_rank,
            author_role_label=role_name,
            author_desk=author.desk or f"{loc.city_name} Bureau",
            category_id=cat.id,
            location_id=loc.id,
            author_id=author.id,
            status=desired_status,
            language=payload.language,
            is_breaking=payload.is_breaking,
            is_featured=payload.is_featured,
            published_at=published_at,
            scheduled_for=payload.scheduled_for,
            is_automated=False,
            publishing_mode="manual",
            manual_author_name=(payload.author_name or "").strip() or None,
            source_name=(payload.source_name or "").strip() or None,
            source_url=(payload.source_url or "").strip() or None,
            seo_title=(payload.seo_title or "").strip() or None,
            seo_description=(payload.seo_description or "").strip() or None,
        )
        self.db.add(article)
        self.db.flush()

        self.db.add(
            NewsApprovalHistory(
                article_id=article.id,
                actor_id=author.id,
                previous_status=None,
                new_status=desired_status,
                action="published" if desired_status == "Published" else ("scheduled" if desired_status == "Scheduled" else "draft_saved"),
                note="Created manually via editorial desk",
            )
        )
        if desired_status == "Published":
            self.db.add(
                NewsPublicationHistory(
                    article_id=article.id,
                    published_by_id=author.id,
                    publishing_mode="manual",
                    channel="manual",
                    source_name=article.source_name or "Ahmedabad & Gujarat Pulse",
                    published_at=published_at or datetime.now(timezone.utc),
                )
            )
        if article.source_name and article.source_url:
            self.db.add(
                NewsSourceAttribution(
                    article_id=article.id,
                    source_name=article.source_name,
                    original_article_url=article.source_url,
                    attribution_text=f"Source: {article.source_name}",
                )
            )

        # Ensure primary language translation exists alongside explicit translations
        translations_in = dict(payload.translations)
        if payload.language not in translations_in:
            paragraphs = [p.strip() for p in payload.content.split("\n\n") if p.strip()]
            self.db.add(
                ArticleTranslation(
                    article_id=article.id,
                    language_code=payload.language,
                    title=payload.title.strip(),
                    short_description=payload.short_description.strip(),
                    content_paragraphs=paragraphs,
                )
            )
        for lang_code, tr in translations_in.items():
            if lang_code in ("en", "gu", "hinglish"):
                self.db.add(
                    ArticleTranslation(
                        article_id=article.id,
                        language_code=lang_code,
                        title=tr.title.strip(),
                        short_description=tr.short_description.strip(),
                        content_paragraphs=tr.content_paragraphs,
                    )
                )

        self._sync_tags(article, payload.tags)
        self.db.commit()
        return serialize_article(self.repo.get_by_identifier(str(article.id)))

    def update_article(
        self, actor: User, identifier: str, payload: ArticleUpdateRequest
    ) -> dict:
        article = self.repo.get_by_identifier(identifier)
        if not article:
            raise HTTPException(status_code=404, detail="Article not found.")
        role_name = actor.role.role_name if actor.role else "Reader"
        if role_name == "Journalist":
            if article.author_id != actor.id or article.status not in ("Draft", "Rejected"):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Journalists can only edit their own Draft or Rejected articles.",
                )

        data = payload.model_dump(exclude_unset=True)
        if "category_id" in data:
            article.category_id = uuid.UUID(data.pop("category_id"))
        if "location_id" in data:
            article.location_id = uuid.UUID(data.pop("location_id"))
        if "author_name" in data:
            article.manual_author_name = (data.pop("author_name") or "").strip() or None
        tags = data.pop("tags", None)
        translations = data.pop("translations", None)

        for field, value in data.items():
            setattr(article, field, value)

        if tags is not None:
            article.tag_links.clear()
            self.db.flush()
            self._sync_tags(article, tags)

        if translations is not None:
            for lang_code, tr in translations.items():
                if lang_code not in ("en", "gu", "hinglish"):
                    continue
                existing = next(
                    (t for t in article.translations if t.language_code == lang_code),
                    None,
                )
                if existing:
                    existing.title = tr["title"]
                    existing.short_description = tr["short_description"]
                    existing.content_paragraphs = tr["content_paragraphs"]
                else:
                    article.translations.append(
                        ArticleTranslation(
                            article_id=article.id,
                            language_code=lang_code,
                            title=tr["title"],
                            short_description=tr["short_description"],
                            content_paragraphs=tr["content_paragraphs"],
                        )
                    )

        self.db.commit()
        return serialize_article(self.repo.get_by_identifier(str(article.id)))

    def transition_status(
        self,
        actor: User,
        identifier: str,
        new_status: str,
        *,
        note: str = "",
        scheduled_for: Optional[datetime] = None,
    ) -> dict:
        article = self.repo.get_by_identifier(identifier)
        if not article:
            raise HTTPException(status_code=404, detail="Article not found.")
        prev_status = article.status
        article.status = new_status
        if new_status == "Published" and not article.published_at:
            article.published_at = datetime.now(timezone.utc)
        if scheduled_for:
            article.scheduled_for = scheduled_for
        if note:
            article.review_note = note

        self.db.add(
            NewsApprovalHistory(
                article_id=article.id,
                actor_id=actor.id,
                previous_status=prev_status,
                new_status=new_status,
                action=new_status.lower().replace(" ", "_"),
                note=note or f"Status updated from {prev_status} to {new_status}",
            )
        )
        if new_status == "Published":
            self.db.add(
                NewsPublicationHistory(
                    article_id=article.id,
                    published_by_id=actor.id,
                    publishing_mode=article.publishing_mode or "manual",
                    channel="automated" if article.is_automated else "manual",
                    source_name=article.source_name or "Ahmedabad & Gujarat Pulse",
                    published_at=article.published_at or datetime.now(timezone.utc),
                )
            )

        self.db.add(
            Notification(
                user_id=article.author_id,
                title=f"Article Status: {new_status}",
                message=f"'{article.title}' is now {new_status}." + (f" Note: {note}" if note else ""),
                notification_type="editorial",
            )
        )
        self.db.commit()
        return serialize_article(self.repo.get_by_identifier(str(article.id)))

    def toggle_flag(
        self, identifier: str, *, is_breaking: Optional[bool] = None, is_featured: Optional[bool] = None
    ) -> dict:
        article = self.repo.get_by_identifier(identifier)
        if not article:
            raise HTTPException(status_code=404, detail="Article not found.")
        if is_breaking is not None:
            article.is_breaking = is_breaking
        if is_featured is not None:
            article.is_featured = is_featured
        self.db.commit()
        return serialize_article(self.repo.get_by_identifier(str(article.id)))

    def delete_article(self, identifier: str) -> dict:
        article = self.repo.get_by_identifier(identifier)
        if not article:
            raise HTTPException(status_code=404, detail="Article not found.")
        self.db.delete(article)
        self.db.commit()
        return {"ok": True, "deleted": identifier}

    def _sync_tags(self, article: Article, tags: List[str]) -> None:
        seen = set()
        for raw in tags:
            name = raw.strip()
            if not name or name.lower() in seen:
                continue
            seen.add(name.lower())
            slug = _slugify(name)
            tag = self.db.scalar(select(Tag).where(Tag.slug == slug))
            if not tag:
                tag = Tag(name=name, slug=slug)
                self.db.add(tag)
                self.db.flush()
            self.db.add(ArticleTag(article_id=article.id, tag_id=tag.id))
