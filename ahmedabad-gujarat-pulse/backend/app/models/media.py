from datetime import datetime
from typing import Optional
import uuid

from sqlalchemy import DateTime, ForeignKey, Index, Integer, LargeBinary, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, UUIDPrimaryKeyMixin


class Media(UUIDPrimaryKeyMixin, Base):
    """Uploaded image/media metadata."""

    __tablename__ = "media"
    __table_args__ = (Index("ix_pulse_media_uploaded_by", "uploaded_by"),)

    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    file_type: Mapped[str] = mapped_column(String(80), nullable=False)
    byte_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    binary_data: Mapped[Optional[bytes]] = mapped_column(LargeBinary, nullable=True)
    uploaded_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    uploader: Mapped[Optional["User"]] = relationship(
        "User", back_populates="media_uploads"
    )


class NewsletterSubscriber(UUIDPrimaryKeyMixin, Base):
    """Newsletter subscriber emails."""

    __tablename__ = "newsletter_subscribers"

    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    subscribed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
