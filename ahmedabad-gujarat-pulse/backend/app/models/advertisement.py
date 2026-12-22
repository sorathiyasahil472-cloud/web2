from datetime import date
from typing import Optional

from sqlalchemy import Date, Index, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Advertisement(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Promotional campaigns and placement banners."""

    __tablename__ = "advertisements"
    __table_args__ = (Index("ix_pulse_ads_placement_status", "placement", "status"),)

    title: Mapped[str] = mapped_column(String(180), nullable=False)
    advertiser_name: Mapped[str] = mapped_column(String(140), nullable=False)
    image: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    target_url: Mapped[str] = mapped_column(String(512), nullable=False)
    placement: Mapped[str] = mapped_column(
        String(60), nullable=False, default="sidebar"
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="Active")
