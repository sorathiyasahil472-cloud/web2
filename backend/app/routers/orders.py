from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.features import ShippingMethod
from app.models.user import User
from app.schemas.order import (
    CancelOrderRequest,
    CreateOrderRequest,
    ReturnRequestCreate,
)
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.get("/shipping-methods")
def list_shipping_methods(db: Session = Depends(get_db)):
    """Return available shipping methods."""
    methods = db.scalars(
        select(ShippingMethod).where(ShippingMethod.is_active.is_(True))
    ).all()
    return [
        {
            "id": str(m.id),
            "code": m.code,
            "name": m.name,
            "description": m.description or "",
            "cost": float(m.cost),
            "freeThreshold": float(m.free_threshold)
            if m.free_threshold is not None
            else None,
            "estimatedDays": m.estimated_days,
        }
        for m in methods
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_order(
    payload: CreateOrderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Validate address, cart/items, stock, and totals on server and create an order."""
    return OrderService(db).create_order(current_user, payload)


@router.get("")
def list_my_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return order history for the authenticated user."""
    return OrderService(db).list_orders(current_user)


@router.get("/{order_id}")
def get_order_details(
    order_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get order details by order number (e.g. TDV-842190) or UUID."""
    return OrderService(db).get_order(current_user, order_id)


@router.post("/{order_id}/cancel")
def cancel_order(
    order_id: str,
    payload: CancelOrderRequest = CancelOrderRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Cancel an order and safely restore inventory."""
    return OrderService(db).cancel_order(
        current_user, order_id, payload.reason or "Cancelled by customer"
    )


@router.post("/{order_id}/return", status_code=status.HTTP_201_CREATED)
def request_order_return(
    order_id: str,
    payload: ReturnRequestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit a return request for a delivered order."""
    return OrderService(db).request_return(current_user, order_id, payload)
