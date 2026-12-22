from typing import Optional

from sqlalchemy import Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Business(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Local business listings (Cafés, Restaurants, Startups, Local Shops, Services)."""

    __tablename__ = "businesses"
    __table_args__ = (
        Index("ix_pulse_businesses_city", "city"),
        Index("ix_pulse_businesses_category", "category"),
    )

    business_name: Mapped[str] = mapped_column(String(180), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    neighborhood: Mapped[Optional[str]] = mapped_column(String(140), nullable=True)
    specialty: Mapped[Optional[str]] = mapped_column(String(220), nullable=True)
    price_for_two: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    rating: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    badge: Mapped[Optional[str]] = mapped_column(String(60), nullable=True)
    address: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    city: Mapped[str] = mapped_column(String(100), nullable=False, default="Ahmedabad")
    contact: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    website: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    image: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="Active")
