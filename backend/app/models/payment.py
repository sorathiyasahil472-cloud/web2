from decimal import Decimal
from typing import List, Optional
import uuid

from sqlalchemy import CheckConstraint, ForeignKey, Index, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Payment(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Payment record linked to an order with idempotency protection."""

    __tablename__ = "payments"
    __table_args__ = (
        Index("ix_payments_order_id", "order_id"),
        Index("ix_payments_provider_order_id", "provider_order_id"),
        Index("ix_payments_idempotency_key", "idempotency_key", unique=True),
        CheckConstraint("amount >= 0", name="ck_payment_amount_nonneg"),
    )

    order_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
    )
    provider: Mapped[str] = mapped_column(String(50), nullable=False)
    provider_order_id: Mapped[Optional[str]] = mapped_column(
        String(120), nullable=True
    )
    provider_payment_id: Mapped[Optional[str]] = mapped_column(
        String(120), unique=True, nullable=True
    )
    idempotency_key: Mapped[str] = mapped_column(
        String(120), unique=True, nullable=False
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(10), nullable=False, default="USD")
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="Created")

    order: Mapped["Order"] = relationship("Order", back_populates="payments")
    transactions: Mapped[List["PaymentTransaction"]] = relationship(
        "PaymentTransaction",
        back_populates="payment",
        cascade="all, delete-orphan",
    )


class PaymentTransaction(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Immutable audit log of gateway events, verification results, and webhooks."""

    __tablename__ = "payment_transactions"
    __table_args__ = (Index("ix_payment_transactions_payment_id", "payment_id"),)

    payment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("payments.id", ondelete="CASCADE"),
        nullable=False,
    )
    event_type: Mapped[str] = mapped_column(String(80), nullable=False)
    gateway_transaction_id: Mapped[Optional[str]] = mapped_column(
        String(120), nullable=True
    )
    status: Mapped[str] = mapped_column(String(40), nullable=False)
    raw_payload: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    payment: Mapped["Payment"] = relationship("Payment", back_populates="transactions")
