from typing import List, Optional
import uuid

from sqlalchemy import Boolean, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Brand(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Multi-brand fashion house entity (Amiri, Chrome Hearts, Rolex, etc.)."""

    __tablename__ = "brands"
    __table_args__ = (
        Index("ix_brands_slug", "slug", unique=True),
        Index("ix_brands_is_active", "is_active"),
    )

    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(140), unique=True, nullable=False)
    monogram: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    origin: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    founded: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    tagline: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    logo_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    card_image_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    banner_image_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    collections: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    featured: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    products: Mapped[List["Product"]] = relationship(
        "Product",
        back_populates="brand",
        cascade="all, delete-orphan",
    )
    brand_categories: Mapped[List["BrandCategory"]] = relationship(
        "BrandCategory",
        back_populates="brand",
        cascade="all, delete-orphan",
    )


class BrandCategory(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Many-to-many association between brands and categories."""

    __tablename__ = "brand_categories"
    __table_args__ = (
        UniqueConstraint("brand_id", "category_id", name="uq_brand_category"),
        Index("ix_brand_categories_brand_id", "brand_id"),
        Index("ix_brand_categories_category_id", "category_id"),
    )

    brand_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("brands.id", ondelete="CASCADE"),
        nullable=False,
    )
    category_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=False,
    )

    brand: Mapped["Brand"] = relationship("Brand", back_populates="brand_categories")
    category: Mapped["Category"] = relationship(
        "Category", back_populates="brand_categories"
    )
