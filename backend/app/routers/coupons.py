from datetime import datetime, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.repositories.shopping_repo import ShoppingRepository
from app.schemas.shopping import CouponValidateRequest

router = APIRouter(prefix="/coupons", tags=["Coupons"])


@router.post("/validate")
def validate_coupon(
    payload: CouponValidateRequest, db: Session = Depends(get_db)
):
    """Validate a promotional coupon code and calculate discount preview."""
    coupon = ShoppingRepository(db).get_coupon_by_code(payload.code)
    if not coupon or not coupon.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid or inactive coupon code.",
        )
    if coupon.expires_at and coupon.expires_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Coupon has expired."
        )
    if coupon.max_uses is not None and coupon.used_count >= coupon.max_uses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Coupon usage limit reached.",
        )
    subtotal = Decimal(str(payload.subtotal))
    if subtotal < coupon.min_order_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Minimum order amount is ${coupon.min_order_amount}.",
        )

    if coupon.discount_type == "percentage":
        discount_amount = (
            subtotal * coupon.discount_value / Decimal("100")
        ).quantize(Decimal("0.01"))
    else:
        discount_amount = min(subtotal, coupon.discount_value)

    return {
        "valid": True,
        "code": coupon.code,
        "discountType": coupon.discount_type,
        "discountValue": float(coupon.discount_value),
        "discountAmount": float(discount_amount),
        "description": coupon.description or "",
    }
