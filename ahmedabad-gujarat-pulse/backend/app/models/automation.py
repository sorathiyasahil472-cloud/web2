"""ORM models for Automated News Fetching, Processing, Attribution, and Auditing."""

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
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class NewsSource(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Configured RSS feed or authorized external news API source."""

    __tablename__ = "news_sources"
    __table_args__ = (
        Index("ix_news_sources_is_enabled", "is_enabled"),
        Index("ix_news_sources_source_type", "source_type"),
    )

    name: Mapped[str] = mapped_column(String(160), nullable=False, unique=True)
    source_type: Mapped[str] = mapped_column(String(24), nullable=False, default="rss")
    feed_url: Mapped[str] = mapped_column(String(768), nullable=False)
    api_key_env_var: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)

    default_category_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    default_location_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("locations.id", ondelete="SET NULL"),
        nullable=True,
    )

    fetch_interval_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=45)
    is_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    is_trusted_auto_publish: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )
    attribution_label: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)

    last_fetched_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_success_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_status: Mapped[str] = mapped_column(String(32), nullable=False, default="never")
    last_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    articles_fetched_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    default_category: Mapped[Optional["Category"]] = relationship("Category")
    default_location: Mapped[Optional["Location"]] = relationship("Location")
    fetch_jobs: Mapped[List["AutomatedFetchJob"]] = relationship(
        "AutomatedFetchJob",
        back_populates="source",
        cascade="all, delete-orphan",
    )
    imported_articles: Mapped[List["ImportedArticle"]] = relationship(
        "ImportedArticle",
        back_populates="source",
        cascade="all, delete-orphan",
    )


class AutomationSetting(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Global Automated News Publishing Mode & Scheduler configuration."""

    __tablename__ = "automation_settings"

    key: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, default="global")
    # Publishing Modes:
    # - automatic: Auto-publish validated articles from trusted sources
    # - manual_approval (default): Fetch automatically, save as Pending Review
    # - manual_only: Disable automated publishing; admin controls all publishing
    publishing_mode: Mapped[str] = mapped_column(
        String(32), nullable=False, default="manual_approval"
    )
    global_fetch_interval_minutes: Mapped[int] = mapped_column(
        Integer, nullable=False, default=45
    )
    ai_summary_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    max_articles_per_fetch: Mapped[int] = mapped_column(Integer, nullable=False, default=15)
    last_run_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    next_run_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class AutomatedFetchJob(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Execution history and diagnostics for each automated or manual fetch run."""

    __tablename__ = "automated_fetch_jobs"
    __table_args__ = (
        Index("ix_automated_fetch_jobs_status", "status"),
        Index("ix_automated_fetch_jobs_started_at", "started_at"),
    )

    source_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("news_sources.id", ondelete="CASCADE"),
        nullable=True,
    )
    trigger_type: Mapped[str] = mapped_column(String(32), nullable=False, default="scheduled")
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="running")
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    finished_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    items_found: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    items_saved: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    items_published: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    items_pending: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    items_duplicate: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    items_failed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    log_details: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    source: Mapped[Optional["NewsSource"]] = relationship(
        "NewsSource", back_populates="fetch_jobs"
    )
    imported_articles: Mapped[List["ImportedArticle"]] = relationship(
        "ImportedArticle", back_populates="job"
    )


class ImportedArticle(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Ingestion ledger tracking every fetched item, duplicates, and failures."""

    __tablename__ = "imported_articles"
    __table_args__ = (
        Index("ix_imported_articles_fingerprint", "fingerprint"),
        Index("ix_imported_articles_ingest_status", "ingest_status"),
        Index("ix_imported_articles_source_id", "source_id"),
    )

    source_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("news_sources.id", ondelete="CASCADE"),
        nullable=False,
    )
    job_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("automated_fetch_jobs.id", ondelete="SET NULL"),
        nullable=True,
    )
    article_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("articles.id", ondelete="SET NULL"),
        nullable=True,
    )

    external_identifier: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    original_url: Mapped[str] = mapped_column(String(768), nullable=False)
    source_name: Mapped[str] = mapped_column(String(160), nullable=False)
    raw_title: Mapped[str] = mapped_column(String(360), nullable=False)
    raw_summary: Mapped[str] = mapped_column(Text, nullable=False, default="")
    detected_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    detected_city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    fingerprint: Mapped[str] = mapped_column(String(64), nullable=False)

    # ingest_status: published | pending_review | draft | duplicate | rejected | failed
    ingest_status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending_review")
    publishing_mode: Mapped[str] = mapped_column(
        String(32), nullable=False, default="manual_approval"
    )
    source_published_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    error_detail: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    source: Mapped["NewsSource"] = relationship(
        "NewsSource", back_populates="imported_articles"
    )
    job: Mapped[Optional["AutomatedFetchJob"]] = relationship(
        "AutomatedFetchJob", back_populates="imported_articles"
    )
    article: Mapped[Optional["Article"]] = relationship("Article")


class NewsApprovalHistory(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Audit trail of every editorial/automated approval or rejection event."""

    __tablename__ = "news_approval_history"
    __table_args__ = (
        Index("ix_news_approval_history_article_id", "article_id"),
    )

    article_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("articles.id", ondelete="CASCADE"),
        nullable=False,
    )
    actor_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    previous_status: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    new_status: Mapped[str] = mapped_column(String(40), nullable=False)
    action: Mapped[str] = mapped_column(String(48), nullable=False)
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    article: Mapped["Article"] = relationship(
        "Article", back_populates="approval_history"
    )
    actor: Mapped[Optional["User"]] = relationship("User")


class NewsPublicationHistory(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """History of automated and manual article publications."""

    __tablename__ = "news_publication_history"
    __table_args__ = (
        Index("ix_news_publication_history_article_id", "article_id"),
        Index("ix_news_publication_history_published_at", "published_at"),
    )

    article_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("articles.id", ondelete="CASCADE"),
        nullable=False,
    )
    published_by_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    publishing_mode: Mapped[str] = mapped_column(String(32), nullable=False, default="manual")
    channel: Mapped[str] = mapped_column(String(32), nullable=False, default="manual")
    source_name: Mapped[Optional[str]] = mapped_column(String(160), nullable=True)
    published_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )

    article: Mapped["Article"] = relationship(
        "Article", back_populates="publication_history"
    )


class NewsSourceAttribution(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Preserves original source metadata and clickable attribution link per article."""

    __tablename__ = "news_source_attributions"
    __table_args__ = (
        Index("ix_news_source_attributions_article_id", "article_id", unique=True),
    )

    article_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("articles.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    source_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("news_sources.id", ondelete="SET NULL"),
        nullable=True,
    )
    source_name: Mapped[str] = mapped_column(String(160), nullable=False)
    original_article_url: Mapped[str] = mapped_column(String(768), nullable=False)
    source_feed_url: Mapped[Optional[str]] = mapped_column(String(768), nullable=True)
    source_published_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    fetched_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    attribution_text: Mapped[str] = mapped_column(
        String(320), nullable=False, default=""
    )

    article: Mapped["Article"] = relationship(
        "Article", back_populates="attribution"
    )
