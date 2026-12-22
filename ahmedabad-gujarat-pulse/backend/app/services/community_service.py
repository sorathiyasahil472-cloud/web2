import re
from typing import List, Optional
import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.advertisement import Advertisement
from app.models.bookmark import Bookmark
from app.models.business import Business
from app.models.category import Category
from app.models.event import Event
from app.models.location import Location
from app.models.media import NewsletterSubscriber
from app.models.notification import Notification
from app.models.user import User
from app.repositories.article_repo import ArticleRepository
from app.repositories.community_repo import CommunityRepository
from app.repositories.user_repo import UserRepository
from app.schemas.content import (
    AdvertisementCreateRequest,
    BusinessCreateRequest,
    BusinessUpdateRequest,
    CategoryCreateRequest,
    CategoryUpdateRequest,
    EventCreateRequest,
    EventUpdateRequest,
)
from app.utils.serializers import (
    serialize_advertisement,
    serialize_article,
    serialize_business,
    serialize_category,
    serialize_event,
    serialize_location,
)


def _slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower().strip()).strip("-")


class CommunityService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = CommunityRepository(db)
        self.article_repo = ArticleRepository(db)
        self.user_repo = UserRepository(db)

    def list_categories(self) -> List[dict]:
        return [serialize_category(c) for c in self.repo.list_categories()]

    def get_category(self, slug: str) -> dict:
        cat = self.repo.get_category_by_slug(slug)
        if not cat:
            raise HTTPException(status_code=404, detail="Category not found.")
        return serialize_category(cat)

    def create_category(self, payload: CategoryCreateRequest) -> dict:
        slug = _slugify(payload.slug or payload.name)
        if self.repo.get_category_by_slug(slug):
            raise HTTPException(status_code=409, detail="Category already exists.")
        cat = Category(
            name=payload.name.strip(),
            slug=slug,
            description=payload.description,
            parent_id=uuid.UUID(payload.parent_id) if payload.parent_id else None,
            is_active=payload.is_active,
        )
        self.db.add(cat)
        self.db.commit()
        self.db.refresh(cat)
        return serialize_category(cat)

    def update_category(self, cid: uuid.UUID, payload: CategoryUpdateRequest) -> dict:
        cat = self.repo.get_category_by_id(cid)
        if not cat:
            raise HTTPException(status_code=404, detail="Category not found.")
        data = payload.model_dump(exclude_unset=True)
        if "parent_id" in data:
            cat.parent_id = uuid.UUID(data.pop("parent_id")) if data["parent_id"] else None
        for k, v in data.items():
            setattr(cat, k, v)
        self.db.commit()
        self.db.refresh(cat)
        return serialize_category(cat)

    def delete_category(self, cid: uuid.UUID) -> dict:
        cat = self.repo.get_category_by_id(cid)
        if not cat:
            raise HTTPException(status_code=404, detail="Category not found.")
        cat.is_active = False
        self.db.commit()
        return {"ok": True, "id": str(cat.id), "is_active": False}

    def list_locations(self) -> List[dict]:
        return [serialize_location(loc) for loc in self.repo.list_locations()]

    def list_districts(self) -> List[str]:
        locs = self.repo.list_locations()
        return sorted({loc.district for loc in locs if loc.district})

    def list_events(
        self,
        *,
        city: Optional[str] = None,
        event_type: Optional[str] = None,
        category: Optional[str] = None,
        q: Optional[str] = None,
        timeframe: Optional[str] = None,
    ) -> List[dict]:
        events = self.repo.list_events(
            city=city,
            event_type=event_type,
            category=category,
            q=q,
            timeframe=timeframe,
        )
        return [serialize_event(e) for e in events]

    def get_event(self, event_id: uuid.UUID) -> dict:
        evt = self.repo.get_event(event_id)
        if not evt:
            raise HTTPException(status_code=404, detail="Event not found.")
        return serialize_event(evt)

    def create_event(self, payload: EventCreateRequest) -> dict:
        loc = self.db.get(Location, uuid.UUID(payload.location_id))
        if not loc:
            raise HTTPException(status_code=404, detail="Location not found.")
        evt = Event(
            title=payload.title.strip(),
            description=payload.description,
            event_type=payload.event_type,
            location_id=loc.id,
            venue=payload.venue,
            event_date=payload.event_date,
            event_time=payload.event_time,
            price_label=payload.price_label,
            ticket_url=payload.ticket_url,
            image=payload.image,
            category_id=uuid.UUID(payload.category_id) if payload.category_id else None,
            status=payload.status,
        )
        self.db.add(evt)
        self.db.commit()
        return serialize_event(self.repo.get_event(evt.id))

    def update_event(self, event_id: uuid.UUID, payload: EventUpdateRequest) -> dict:
        evt = self.repo.get_event(event_id)
        if not evt:
            raise HTTPException(status_code=404, detail="Event not found.")
        data = payload.model_dump(exclude_unset=True)
        if "location_id" in data:
            evt.location_id = uuid.UUID(data.pop("location_id"))
        for k, v in data.items():
            setattr(evt, k, v)
        self.db.commit()
        return serialize_event(self.repo.get_event(evt.id))

    def delete_event(self, event_id: uuid.UUID) -> dict:
        evt = self.repo.get_event(event_id)
        if not evt:
            raise HTTPException(status_code=404, detail="Event not found.")
        self.db.delete(evt)
        self.db.commit()
        return {"ok": True}

    def list_businesses(
        self,
        *,
        city: Optional[str] = None,
        category: Optional[str] = None,
        q: Optional[str] = None,
    ) -> List[dict]:
        return [
            serialize_business(b)
            for b in self.repo.list_businesses(city=city, category=category, q=q)
        ]

    def get_business(self, biz_id: uuid.UUID) -> dict:
        biz = self.db.get(Business, biz_id)
        if not biz:
            raise HTTPException(status_code=404, detail="Business not found.")
        return serialize_business(biz)

    def create_business(self, payload: BusinessCreateRequest) -> dict:
        biz = Business(**payload.model_dump())
        self.db.add(biz)
        self.db.commit()
        self.db.refresh(biz)
        return serialize_business(biz)

    def update_business(self, biz_id: uuid.UUID, payload: BusinessUpdateRequest) -> dict:
        biz = self.db.get(Business, biz_id)
        if not biz:
            raise HTTPException(status_code=404, detail="Business not found.")
        for k, v in payload.model_dump(exclude_unset=True).items():
            setattr(biz, k, v)
        self.db.commit()
        self.db.refresh(biz)
        return serialize_business(biz)

    def delete_business(self, biz_id: uuid.UUID) -> dict:
        biz = self.db.get(Business, biz_id)
        if not biz:
            raise HTTPException(status_code=404, detail="Business not found.")
        self.db.delete(biz)
        self.db.commit()
        return {"ok": True}

    def list_bookmarks(self, user: User, lang: str = "en") -> dict:
        bookmarks = self.repo.list_bookmarks(user.id)
        articles = []
        ids = []
        slugs = []
        for bm in bookmarks:
            loaded = self.article_repo.get_by_identifier(str(bm.article_id))
            if loaded:
                ids.append(str(loaded.id))
                slugs.append(loaded.slug)
                articles.append(serialize_article(loaded, lang=lang))
        return {"articleIds": ids, "articleSlugs": slugs, "items": articles}

    def add_bookmark(self, user: User, article_identifier: str) -> dict:
        article = self.article_repo.get_by_identifier(article_identifier)
        if not article:
            raise HTTPException(status_code=404, detail="Article not found.")
        existing = self.db.scalar(
            select(Bookmark).where(
                Bookmark.user_id == user.id, Bookmark.article_id == article.id
            )
        )
        if not existing:
            self.db.add(Bookmark(user_id=user.id, article_id=article.id))
            self.db.commit()
        return self.list_bookmarks(user)

    def remove_bookmark(self, user: User, article_identifier: str) -> dict:
        article = self.article_repo.get_by_identifier(article_identifier)
        if not article:
            raise HTTPException(status_code=404, detail="Article not found.")
        bm = self.db.scalar(
            select(Bookmark).where(
                Bookmark.user_id == user.id, Bookmark.article_id == article.id
            )
        )
        if bm:
            self.db.delete(bm)
            self.db.commit()
        return self.list_bookmarks(user)

    def list_notifications(self, user: User) -> list:
        return [
            {
                "id": str(n.id),
                "title": n.title,
                "message": n.message,
                "notification_type": n.notification_type,
                "is_read": n.is_read,
                "created_at": n.created_at.isoformat() if n.created_at else None,
            }
            for n in self.user_repo.list_notifications(user.id)
        ]

    def mark_notification_read(self, user: User, notif_id: uuid.UUID) -> dict:
        notif = self.db.scalar(
            select(Notification).where(
                Notification.id == notif_id, Notification.user_id == user.id
            )
        )
        if notif:
            notif.is_read = True
            self.db.commit()
        return {"ok": True}

    def list_advertisements(self, placement: Optional[str] = None) -> List[dict]:
        return [
            serialize_advertisement(ad)
            for ad in self.repo.list_advertisements(placement=placement)
        ]

    def create_advertisement(self, payload: AdvertisementCreateRequest) -> dict:
        ad = Advertisement(**payload.model_dump())
        self.db.add(ad)
        self.db.commit()
        self.db.refresh(ad)
        return serialize_advertisement(ad)

    def subscribe_newsletter(self, email: str) -> dict:
        cleaned = email.lower().strip()
        existing = self.db.scalar(
            select(NewsletterSubscriber).where(NewsletterSubscriber.email == cleaned)
        )
        if not existing:
            existing = NewsletterSubscriber(email=cleaned)
            self.db.add(existing)
            self.db.commit()
            self.db.refresh(existing)
        return {
            "ok": True,
            "email": existing.email,
            "subscribedAt": existing.subscribed_at.isoformat(),
        }
