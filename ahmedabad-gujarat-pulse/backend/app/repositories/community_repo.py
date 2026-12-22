from datetime import date
from typing import List, Optional
import uuid

from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.advertisement import Advertisement
from app.models.bookmark import Bookmark
from app.models.business import Business
from app.models.category import Category
from app.models.event import Event
from app.models.location import Location


class CommunityRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_categories(self, include_inactive: bool = False) -> List[Category]:
        stmt = select(Category).order_by(Category.name.asc())
        if not include_inactive:
            stmt = stmt.where(Category.is_active.is_(True))
        return list(self.db.scalars(stmt).all())

    def get_category_by_slug(self, slug: str) -> Optional[Category]:
        return self.db.scalar(select(Category).where(Category.slug == slug))

    def get_category_by_id(self, cid: uuid.UUID) -> Optional[Category]:
        return self.db.scalar(select(Category).where(Category.id == cid))

    def list_locations(self) -> List[Location]:
        return list(
            self.db.scalars(select(Location).order_by(Location.city_name.asc())).all()
        )

    def get_location_by_city(self, city_name: str) -> Optional[Location]:
        return self.db.scalar(
            select(Location).where(
                func.lower(Location.city_name) == city_name.lower().strip()
            )
        )

    def list_events(
        self,
        *,
        city: Optional[str] = None,
        event_type: Optional[str] = None,
        category: Optional[str] = None,
        q: Optional[str] = None,
        timeframe: Optional[str] = None,
    ) -> List[Event]:
        stmt = (
            select(Event)
            .options(selectinload(Event.location), selectinload(Event.category))
            .join(Event.location)
        )
        if city:
            stmt = stmt.where(func.lower(Location.city_name) == city.lower().strip())
        if event_type and event_type.lower() != "all":
            stmt = stmt.where(
                func.lower(Event.event_type) == event_type.lower().strip()
            )
        if category:
            stmt = stmt.join(Event.category).where(
                or_(
                    func.lower(Category.name) == category.lower().strip(),
                    func.lower(Category.slug) == category.lower().strip(),
                )
            )
        if q:
            like = f"%{q.strip()}%"
            stmt = stmt.where(
                or_(
                    Event.title.ilike(like),
                    Event.description.ilike(like),
                    Event.venue.ilike(like),
                )
            )
        today = date.today()
        if timeframe == "upcoming":
            stmt = stmt.where(Event.event_date >= today).order_by(asc(Event.event_date))
        elif timeframe == "past":
            stmt = stmt.where(Event.event_date < today).order_by(desc(Event.event_date))
        else:
            stmt = stmt.order_by(asc(Event.event_date))

        return list(self.db.scalars(stmt).all())

    def get_event(self, event_id: uuid.UUID) -> Optional[Event]:
        return self.db.scalar(
            select(Event)
            .options(selectinload(Event.location), selectinload(Event.category))
            .where(Event.id == event_id)
        )

    def list_businesses(
        self,
        *,
        city: Optional[str] = None,
        category: Optional[str] = None,
        q: Optional[str] = None,
    ) -> List[Business]:
        stmt = select(Business).where(Business.status == "Active")
        if city:
            stmt = stmt.where(func.lower(Business.city) == city.lower().strip())
        if category:
            stmt = stmt.where(
                func.lower(Business.category) == category.lower().strip()
            )
        if q:
            like = f"%{q.strip()}%"
            stmt = stmt.where(
                or_(
                    Business.business_name.ilike(like),
                    Business.description.ilike(like),
                    Business.neighborhood.ilike(like),
                    Business.specialty.ilike(like),
                )
            )
        return list(
            self.db.scalars(stmt.order_by(Business.created_at.desc())).all()
        )

    def list_bookmarks(self, user_id: uuid.UUID) -> List[Bookmark]:
        return list(
            self.db.scalars(
                select(Bookmark)
                .options(selectinload(Bookmark.article))
                .where(Bookmark.user_id == user_id)
                .order_by(Bookmark.created_at.desc())
            ).all()
        )

    def list_advertisements(self, placement: Optional[str] = None) -> List[Advertisement]:
        stmt = select(Advertisement).order_by(Advertisement.created_at.desc())
        if placement:
            stmt = stmt.where(
                Advertisement.placement == placement,
                Advertisement.status == "Active",
            )
        return list(self.db.scalars(stmt).all())
