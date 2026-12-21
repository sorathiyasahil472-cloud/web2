import json
import uuid

from fastapi import HTTPException, status
import razorpay
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import (
    verify_razorpay_signature,
    verify_razorpay_webhook_signature,
)
from app.models.features import Notification
from app.models.order import Order, OrderStatusHistory
from app.models.payment import Payment, PaymentTransaction
from app.models.product import Inventory
from app.models.user import User
from app.repositories.order_repo import OrderRepository
from app.schemas.order import CreatePaymentOrderRequest, VerifyPaymentRequest


class PaymentService:
    """Razorpay (test/live) & Cash-on-Delivery payment processing and verification."""

    def __init__(self, db: Session):
        self.db = db
        self.order_repo = OrderRepository(db)
        self.settings = get_settings()

    def create_payment_order(
        self, user: User, payload: CreatePaymentOrderRequest
    ) -> dict:
        order = self.order_repo.get_order_by_identifier(payload.order_id)
        if not order or order.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Order not found."
            )
        if order.payment_status == "Paid":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Order is already paid.",
            )

        idem_key = payload.idempotency_key or f"{order.id}:{payload.provider}"
        existing_payment = self.db.scalar(
            select(Payment).where(Payment.idempotency_key == idem_key)
        )
        if existing_payment:
            return {
                "paymentId": str(existing_payment.id),
                "orderId": order.order_number,
                "provider": existing_payment.provider,
                "providerOrderId": existing_payment.provider_order_id,
                "amount": float(existing_payment.amount),
                "currency": existing_payment.currency,
                "status": existing_payment.status,
                "keyId": self.settings.RAZORPAY_KEY_ID or "rzp_test_placeholder",
                "testMode": self.settings.PAYMENT_TEST_MODE,
            }

        provider = payload.provider.strip()
        is_cod = provider.lower() in ("cod", "cash on delivery")
        provider_order_id = None

        if is_cod:
            provider_order_id = f"cod_{order.order_number}_{uuid.uuid4().hex[:8]}"
            payment_status = "Pending COD"
        else:
            amount_subunits = int(order.total * 100)
            has_live_razorpay = (
                bool(self.settings.RAZORPAY_KEY_ID)
                and bool(self.settings.RAZORPAY_KEY_SECRET)
                and not self.settings.RAZORPAY_KEY_ID.endswith("placeholder")
            )
            if has_live_razorpay and not self.settings.PAYMENT_TEST_MODE:
                client = razorpay.Client(
                    auth=(self.settings.RAZORPAY_KEY_ID, self.settings.RAZORPAY_KEY_SECRET)
                )
                rzp_order = client.order.create(
                    {
                        "amount": amount_subunits,
                        "currency": "USD",
                        "receipt": order.order_number,
                    }
                )
                provider_order_id = rzp_order["id"]
            else:
                provider_order_id = f"order_test_{uuid.uuid4().hex[:14]}"
            payment_status = "Created"

        payment = Payment(
            order_id=order.id,
            provider=provider,
            provider_order_id=provider_order_id,
            idempotency_key=idem_key,
            amount=order.total,
            currency="USD",
            status=payment_status,
        )
        self.db.add(payment)
        self.db.flush()

        self.db.add(
            PaymentTransaction(
                payment_id=payment.id,
                event_type="payment.created",
                gateway_transaction_id=provider_order_id,
                status=payment_status,
                raw_payload={
                    "order_number": order.order_number,
                    "amount": float(order.total),
                    "provider": provider,
                },
            )
        )
        self.db.commit()

        return {
            "paymentId": str(payment.id),
            "orderId": order.order_number,
            "provider": provider,
            "providerOrderId": provider_order_id,
            "amount": float(order.total),
            "currency": "USD",
            "status": payment_status,
            "keyId": self.settings.RAZORPAY_KEY_ID or "rzp_test_placeholder",
            "testMode": self.settings.PAYMENT_TEST_MODE,
        }

    def verify_payment(self, user: User, payload: VerifyPaymentRequest) -> dict:
        order = self.order_repo.get_order_by_identifier(payload.order_id)
        if not order or order.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Order not found."
            )

        payment = self.db.scalar(
            select(Payment)
            .where(
                Payment.order_id == order.id,
                Payment.provider_order_id == payload.razorpay_order_id,
            )
            .with_for_update()
        )
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment order not found.",
            )

        # Idempotent duplicate verification guard
        if payment.status == "Paid":
            return {
                "ok": True,
                "orderId": order.order_number,
                "status": order.status,
                "paymentStatus": order.payment_status,
                "message": "Payment already verified.",
            }

        duplicate_tx = self.db.scalar(
            select(Payment).where(
                Payment.provider_payment_id == payload.razorpay_payment_id
            )
        )
        if duplicate_tx:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Duplicate payment transaction detected.",
            )

        secret = self.settings.RAZORPAY_KEY_SECRET or "rzp_test_secret_placeholder"
        is_valid = verify_razorpay_signature(
            payload.razorpay_order_id,
            payload.razorpay_payment_id,
            payload.razorpay_signature,
            secret,
        )

        if not is_valid:
            payment.status = "Failed"
            self.db.add(
                PaymentTransaction(
                    payment_id=payment.id,
                    event_type="payment.verification_failed",
                    gateway_transaction_id=payload.razorpay_payment_id,
                    status="Failed",
                    raw_payload=payload.model_dump(),
                )
            )
            self.db.commit()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid payment signature.",
            )

        self._finalize_paid_order(order, payment, payload.razorpay_payment_id, payload.model_dump())
        self.db.commit()

        return {
            "ok": True,
            "orderId": order.order_number,
            "status": order.status,
            "paymentStatus": order.payment_status,
            "paymentId": payload.razorpay_payment_id,
        }

    def handle_webhook(self, raw_body: bytes, signature_header: str) -> dict:
        webhook_secret = self.settings.RAZORPAY_WEBHOOK_SECRET
        if webhook_secret and not verify_razorpay_webhook_signature(
            raw_body, signature_header, webhook_secret
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid webhook signature.",
            )

        try:
            event_payload = json.loads(raw_body.decode("utf-8"))
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Malformed webhook JSON payload.",
            ) from exc

        event_name = event_payload.get("event", "")
        entity = (
            event_payload.get("payload", {})
            .get("payment", {})
            .get("entity", {})
        )
        rzp_order_id = entity.get("order_id")
        rzp_payment_id = entity.get("id")

        if not rzp_order_id:
            return {"ok": True, "ignored": True}

        payment = self.db.scalar(
            select(Payment)
            .where(Payment.provider_order_id == rzp_order_id)
            .with_for_update()
        )
        if not payment:
            return {"ok": True, "ignored": True}

        order = self.order_repo.get_order_by_identifier(str(payment.order_id))
        if event_name == "payment.captured" and payment.status != "Paid" and order:
            self._finalize_paid_order(
                order, payment, rzp_payment_id or f"wh_{uuid.uuid4().hex[:10]}", event_payload
            )
        elif event_name == "payment.failed" and payment.status != "Paid":
            payment.status = "Failed"
            if order:
                order.payment_status = "Failed"
            self.db.add(
                PaymentTransaction(
                    payment_id=payment.id,
                    event_type="webhook.payment.failed",
                    gateway_transaction_id=rzp_payment_id,
                    status="Failed",
                    raw_payload=event_payload,
                )
            )
        self.db.commit()
        return {"ok": True, "event": event_name}

    def _finalize_paid_order(
        self, order: Order, payment: Payment, gateway_payment_id: str, raw_payload: dict
    ) -> None:
        payment.status = "Paid"
        payment.provider_payment_id = gateway_payment_id

        # Convert reserved stock into deducted inventory
        for item in order.items:
            if not item.variant_id:
                continue
            inv = self.db.scalar(
                select(Inventory)
                .where(Inventory.variant_id == item.variant_id)
                .with_for_update()
            )
            if inv:
                inv.quantity = max(0, inv.quantity - item.quantity)
                inv.reserved_quantity = max(0, inv.reserved_quantity - item.quantity)

        order.status = "Confirmed"
        order.payment_status = "Paid"
        self.db.add(
            OrderStatusHistory(
                order_id=order.id,
                status="Confirmed",
                note=f"Payment verified ({gateway_payment_id})",
                changed_by=order.user_id,
            )
        )
        self.db.add(
            PaymentTransaction(
                payment_id=payment.id,
                event_type="payment.captured",
                gateway_transaction_id=gateway_payment_id,
                status="Paid",
                raw_payload=raw_payload,
            )
        )
        self.db.add(
            Notification(
                user_id=order.user_id,
                title=f"Payment Confirmed for {order.order_number}",
                message=f"Payment of ${order.total} verified. Your order is confirmed.",
                category="payment",
            )
        )
