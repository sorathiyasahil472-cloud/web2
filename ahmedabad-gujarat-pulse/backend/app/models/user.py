from datetime import datetime
from typing import List, Optional
import uuid

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, TimestampMixin, UUIDPrimaryKeyMixin


class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Registered reader, journalist, editor, content manager, or admin."""

    __tablename__ = "users"
    __table_args__ = (
        Index("ix_pulse_users_email", "email", unique=True),
        Index("ix_pulse_users_role_id", "role_id"),
    )

    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    profile_image: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    city: Mapped[str] = mapped_column(String(80), nullable=False, default="Ahmedabad")
    preferred_language: Mapped[str] = mapped_column(
        String(16), nullable=False, default="en"
    )
    desk: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    role_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("roles.id", ondelete="RESTRICT"),
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    refresh_token_jti: Mapped[Optional[str]] = mapped_column(
        String(120), nullable=True
    )
    last_login_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    role: Mapped["Role"] = relationship("Role", back_populates="users")
    articles: Mapped[List["Article"]] = relationship(
        "Article", back_populates="author"
    )
    bookmarks: Mapped[List["Bookmark"]] = relationship(
        "Bookmark", back_populates="user", cascade="all, delete-orphan"
    )
    notifications: Mapped[List["Notification"]] = relationship(
        "Notification", back_populates="user", cascade="all, delete-orphan"
    )
    media_uploads: Mapped[List["Media"]] = relationship(
        "Media", back_populates="uploader"
    )
