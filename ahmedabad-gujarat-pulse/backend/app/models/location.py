from typing import List, Optional

from sqlalchemy import Index, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Location(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Gujarat city / district location entity."""

    __tablename__ = "locations"
    __table_args__ = (
        UniqueConstraint("city_name", "state", name="uq_location_city_state"),
        Index("ix_pulse_locations_city", "city_name"),
    )

    city_name: Mapped[str] = mapped_column(String(100), nullable=False)
    district: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    state: Mapped[str] = mapped_column(String(100), nullable=False, default="Gujarat")
    country: Mapped[str] = mapped_column(String(100), nullable=False, default="India")

    articles: Mapped[List["Article"]] = relationship(
        "Article", back_populates="location"
    )
    events: Mapped[List["Event"]] = relationship("Event", back_populates="location")
