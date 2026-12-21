from typing import List, Optional
import uuid

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.features import ShippingMethod
from app.models.order import Order
from app.models.payment import Payment


class OrderRepository:
    """Repository for Order, Payment, ShippingMethod, and Return queries."""

    def __init__(self, db: Session):
        self.db = db

    def _base_order_query(self):
        return select(Order).options(
            selectinload(Order.items),
            selectinload(Order.status_history),
            selectinload(Order.payments),
        )

    def list_user_orders(self, user_id: uuid.UUID) -> List[Order]:
        return list(
            self.db.scalars(
                self._base_order_query()
                .where(Order.user_id == user_id)
                .order_by(Order.created_at.desc())
            ).all()
        )

    def list_all_orders(self, skip: int = 0, limit: int = 50) -> List[Order]:
        return list(
            self.db.scalars(
                self._base_order_query()
                .order_by(Order.created_at.desc())
                .offset(skip)
                .limit(limit)
            ).all()
        )

    def get_order_by_identifier(self, identifier: str) -> Optional[Order]:
        stmt = self._base_order_query()
        parsed_uuid: Optional[uuid.UUID] = None
        try:
            parsed_uuid = uuid.UUID(identifier)
        except ValueError:
            parsed_uuid = None

        if parsed_uuid:
            stmt = stmt.where(Order.id == parsed_uuid)
        else:
            stmt = stmt.where(Order.order_number == identifier)
        return self.db.scalar(stmt)

    def get_shipping_method(self, code: str) -> Optional[ShippingMethod]:
        return self.db.scalar(
            select(ShippingMethod).where(
                ShippingMethod.code == code, ShippingMethod.is_active.is_(True)
            )
        )

    def get_payment_by_provider_order(self, provider_order_id: str) -> Optional[Payment]:
        return self.db.scalar(
            select(Payment).where(
                or_(
                    Payment.provider_order_id == provider_order_id,
                    Payment.idempotency_key == provider_order_id,
                )
            )
        )
