from fastapi import APIRouter, Depends, Header, Request, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.schemas.order import CreatePaymentOrderRequest, VerifyPaymentRequest
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/create-order", status_code=status.HTTP_201_CREATED)
def create_payment_order(
    payload: CreatePaymentOrderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Initialize a Razorpay (test/live) or Cash on Delivery payment order."""
    return PaymentService(db).create_payment_order(current_user, payload)


@router.post("/verify")
def verify_payment(
    payload: VerifyPaymentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Verify Razorpay payment signature on the backend and confirm order + deduct stock."""
    return PaymentService(db).verify_payment(current_user, payload)


@router.post("/webhook")
async def payment_webhook(
    request: Request,
    x_razorpay_signature: str = Header(default=""),
    db: Session = Depends(get_db),
):
    """Handle payment gateway webhooks securely with HMAC signature verification."""
    raw_body = await request.body()
    return PaymentService(db).handle_webhook(raw_body, x_razorpay_signature)
