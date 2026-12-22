from datetime import date
from typing import Optional
import uuid

from sqlalchemy import Date, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Event(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Concerts, live music, tech meetups, college fests, workshops, and exhibitions."""

    __tablename__ = "events"
    __table_args__ = (
        Index("ix_pulse_events_date", "event_date"),
        Index("ix_pulse_events_location_id", "location_id"),
    )

    title: Mapped[str] = mapped_column(String(220), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    event_type: Mapped[str] = mapped_column(
        String(60), nullable=False, default="Cultural"
    )
    location_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("locations.id", ondelete="RESTRICT"),
        nullable=False,
    )
    venue: Mapped[str] = mapped_column(String(220), nullable=False)
    event_date: Mapped[date] = mapped_column(Date, nullable=False)
    event_time: Mapped[str] = mapped_column(String(80), nullable=False, default="")
    price_label: Mapped[str] = mapped_column(
        String(120), nullable=False, default="Free"
    )
    ticket_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    image: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    category_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    status: Mapped[str] = mapped_column(
        String(40), nullable=False, default="Published"
    )

    location: Mapped["Location"] = relationship("Location", back_populates="events")
    category: Mapped[Optional["Category"]] = relationship(
        "Category", back_populates="events"
    )
