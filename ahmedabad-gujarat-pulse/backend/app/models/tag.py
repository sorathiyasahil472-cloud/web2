from typing import List
import uuid

from sqlalchemy import ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Tag(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Editorial topic tag."""

    __tablename__ = "tags"
    __table_args__ = (Index("ix_pulse_tags_slug", "slug", unique=True),)

    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    article_links: Mapped[List["ArticleTag"]] = relationship(
        "ArticleTag", back_populates="tag", cascade="all, delete-orphan"
    )


class ArticleTag(Base):
    """Many-to-many junction table between articles and tags."""

    __tablename__ = "article_tags"
    __table_args__ = (
        Index("ix_article_tags_article_id", "article_id"),
        Index("ix_article_tags_tag_id", "tag_id"),
    )

    article_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("articles.id", ondelete="CASCADE"),
        primary_key=True,
    )
    tag_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tags.id", ondelete="CASCADE"),
        primary_key=True,
    )

    article: Mapped["Article"] = relationship("Article", back_populates="tag_links")
    tag: Mapped["Tag"] = relationship("Tag", back_populates="article_links")
