from datetime import datetime
from typing import List, Optional
import uuid

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Article(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Core news article with workflow status, city/category links, and translations."""

    __tablename__ = "articles"
    __table_args__ = (
        Index("ix_pulse_articles_slug", "slug", unique=True),
        Index("ix_pulse_articles_status", "status"),
        Index("ix_pulse_articles_category_id", "category_id"),
        Index("ix_pulse_articles_location_id", "location_id"),
        Index("ix_pulse_articles_published_at", "published_at"),
        Index("ix_pulse_articles_fingerprint", "fingerprint"),
        Index("ix_pulse_articles_is_automated", "is_automated"),
    )

    title: Mapped[str] = mapped_column(String(280), nullable=False)
    slug: Mapped[str] = mapped_column(String(280), unique=True, nullable=False)
    short_description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")
    featured_image: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    image_caption: Mapped[Optional[str]] = mapped_column(String(400), nullable=True)

    sub_topic: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)
    reading_time: Mapped[int] = mapped_column(Integer, nullable=False, default=4)
    hero_rank: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    author_role_label: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    author_desk: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)

    category_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False,
    )
    location_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("locations.id", ondelete="RESTRICT"),
        nullable=False,
    )
    author_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(String(40), nullable=False, default="Draft")
    language: Mapped[str] = mapped_column(String(16), nullable=False, default="en")
    is_breaking: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    published_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    scheduled_for: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    review_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Automated & Hybrid News fields
    is_automated: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    source_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("news_sources.id", ondelete="SET NULL"),
        nullable=True,
    )
    source_name: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(String(768), nullable=True)
    external_id: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    fingerprint: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    publishing_mode: Mapped[str] = mapped_column(String(32), nullable=False, default="manual")
    fetched_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    manual_author_name: Mapped[Optional[str]] = mapped_column(String(140), nullable=True)
    seo_title: Mapped[Optional[str]] = mapped_column(String(320), nullable=True)
    seo_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    category: Mapped["Category"] = relationship("Category", back_populates="articles")
    location: Mapped["Location"] = relationship("Location", back_populates="articles")
    author: Mapped["User"] = relationship("User", back_populates="articles")
    translations: Mapped[List["ArticleTranslation"]] = relationship(
        "ArticleTranslation",
        back_populates="article",
        cascade="all, delete-orphan",
    )
    tag_links: Mapped[List["ArticleTag"]] = relationship(
        "ArticleTag",
        back_populates="article",
        cascade="all, delete-orphan",
    )
    bookmarks: Mapped[List["Bookmark"]] = relationship(
        "Bookmark",
        back_populates="article",
        cascade="all, delete-orphan",
    )
    views: Mapped[List["ArticleView"]] = relationship(
        "ArticleView",
        back_populates="article",
        cascade="all, delete-orphan",
    )
    source: Mapped[Optional["NewsSource"]] = relationship("NewsSource")
    approval_history: Mapped[List["NewsApprovalHistory"]] = relationship(
        "NewsApprovalHistory",
        back_populates="article",
        cascade="all, delete-orphan",
        order_by="NewsApprovalHistory.created_at.desc()",
    )
    publication_history: Mapped[List["NewsPublicationHistory"]] = relationship(
        "NewsPublicationHistory",
        back_populates="article",
        cascade="all, delete-orphan",
        order_by="NewsPublicationHistory.published_at.desc()",
    )
    attribution: Mapped[Optional["NewsSourceAttribution"]] = relationship(
        "NewsSourceAttribution",
        back_populates="article",
        uselist=False,
        cascade="all, delete-orphan",
    )


class ArticleTranslation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Scalable multilingual translation table supporting en, gu, and hinglish."""

    __tablename__ = "article_translations"
    __table_args__ = (
        UniqueConstraint("article_id", "language_code", name="uq_article_lang"),
        Index("ix_article_translations_article_id", "article_id"),
        Index("ix_article_translations_lang", "language_code"),
    )

    article_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("articles.id", ondelete="CASCADE"),
        nullable=False,
    )
    language_code: Mapped[str] = mapped_column(String(16), nullable=False)
    title: Mapped[str] = mapped_column(String(320), nullable=False)
    short_description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    content_paragraphs: Mapped[list] = mapped_column(
        JSONB, nullable=False, default=list
    )

    article: Mapped["Article"] = relationship("Article", back_populates="translations")


class ArticleView(UUIDPrimaryKeyMixin, Base):
    """Analytics tracking for article reads."""

    __tablename__ = "article_views"
    __table_args__ = (
        Index("ix_article_views_article_id", "article_id"),
        Index("ix_article_views_viewed_at", "viewed_at"),
    )

    article_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("articles.id", ondelete="CASCADE"),
        nullable=False,
    )
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    viewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )

    article: Mapped["Article"] = relationship("Article", back_populates="views")
