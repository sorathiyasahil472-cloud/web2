from datetime import datetime, timezone
from decimal import Decimal
import random
from typing import List, Optional
import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.features import Coupon, Notification, ReturnRequest
from app.models.order import Order, OrderItem, OrderStatusHistory
from app.models.product import Inventory, ProductVariant
from app.models.user import User
from app.repositories.catalog_repo import CatalogRepository
from app.repositories.order_repo import OrderRepository
from app.repositories.shopping_repo import ShoppingRepository
from app.schemas.order import CreateOrderRequest, ReturnRequestCreate
from app.utils.serializers import compute_effective_unit_price, serialize_order

VALID_ORDER_STATUSES = [
    "Pending",
    "Confirmed",
    "Processing",
    "Shipped",
    "Out for Delivery",
    "Delivered",
    "Cancelled",
    "Returned",
    "Refunded",
]


class OrderService:
    """Transactional order creation, inventory locking, cancellation, and returns."""

    def __init__(self, db: Session):
        self.db = db
        self.order_repo = OrderRepository(db)
        self.catalog_repo = CatalogRepository(db)
        self.shopping_repo = ShoppingRepository(db)

    def list_orders(self, user: User) -> List[dict]:
        return [serialize_order(o) for o in self.order_repo.list_user_orders(user.id)]

    def get_order(self, user: User, identifier: str) -> dict:
        order = self.order_repo.get_order_by_identifier(identifier)
        role_name = user.role.name if user.role else "Customer"
        if not order or (
            order.user_id != user.id and role_name not in ("Admin", "Super Admin")
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Order not found."
            )
        return serialize_order(order)

    def create_order(self, user: User, payload: CreateOrderRequest) -> dict:
        shipping_addr = payload.shippingAddress.model_dump()
        billing_addr = (
            payload.billingAddress.model_dump()
            if payload.billingAddress
            else shipping_addr
        )

        # Resolve requested items: explicit items or user's persistent DB cart
        cart = self.shopping_repo.get_or_create_cart(user.id)
        requested_lines = []
        used_db_cart = False

        if payload.items:
            for item_in in payload.items:
                product = self.catalog_repo.get_product_by_identifier(
                    item_in.productId
                )
                if not product or product.status != "active":
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Product {item_in.productId} is unavailable.",
                    )
                variant = self._match_variant(
                    product, item_in.variantId, item_in.size, item_in.color
                )
                requested_lines.append((product, variant, item_in.quantity))
        else:
            if not cart.items:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Shopping bag is empty.",
                )
            used_db_cart = True
            for ci in cart.items:
                requested_lines.append((ci.product, ci.variant, ci.quantity))

        payment_method = payload.paymentMethod.strip()
        is_cod = payment_method.lower() in ("cod", "cash on delivery")
        initial_status = "Confirmed" if is_cod else "Pending"
        initial_payment_status = "Pending COD" if is_cod else "Pending"

        subtotal = Decimal("0.00")
        discounted_subtotal = Decimal("0.00")
        order_items_to_create: List[OrderItem] = []

        # Lock inventory rows inside transaction to avoid race conditions
        for product, variant, qty in requested_lines:
            inv = self.db.scalar(
                select(Inventory)
                .where(Inventory.variant_id == variant.id)
                .with_for_update()
            )
            available = max(0, (inv.quantity - inv.reserved_quantity)) if inv else 0
            if available < qty:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail=f"Insufficient stock for {product.name} ({variant.size} / {variant.color_name}). Available: {available}.",
                )

            if is_cod:
                inv.quantity -= qty
            else:
                inv.reserved_quantity += qty

            base_price = (
                variant.price_override
                if variant.price_override is not None
                else product.regular_price
            )
            unit_price = compute_effective_unit_price(
                product.regular_price,
                product.discount_percent,
                variant.price_override,
            )
            line_total = (unit_price * qty).quantize(Decimal("0.01"))
            subtotal += (base_price * qty).quantize(Decimal("0.01"))
            discounted_subtotal += line_total

            images = sorted(product.images, key=lambda img: img.sort_order)
            primary_image = images[0].image_url if images else ""

            order_items_to_create.append(
                OrderItem(
                    product_id=product.id,
                    variant_id=variant.id,
                    product_code=product.code,
                    product_name=product.name,
                    brand_name=product.brand.name if product.brand else "",
                    size=variant.size,
                    color=variant.color_name,
                    image_url=primary_image,
                    quantity=qty,
                    unit_price=unit_price,
                    line_total=line_total,
                )
            )

        discount_savings = max(Decimal("0.00"), subtotal - discounted_subtotal)

        # Validate coupon on server
        coupon: Optional[Coupon] = None
        coupon_discount = Decimal("0.00")
        if payload.couponCode:
            coupon = self._validate_coupon(payload.couponCode, discounted_subtotal)
            if coupon.discount_type == "percentage":
                coupon_discount = (
                    discounted_subtotal * coupon.discount_value / Decimal("100")
                ).quantize(Decimal("0.01"))
            else:
                coupon_discount = min(discounted_subtotal, coupon.discount_value)
            coupon.used_count += 1

        after_coupon = max(Decimal("0.00"), discounted_subtotal - coupon_discount)

        # Compute shipping on server
        shipping_method = self.order_repo.get_shipping_method(
            payload.shippingMethodCode
        )
        shipping_cost = Decimal("0.00")
        if shipping_method:
            if (
                shipping_method.free_threshold is None
                or after_coupon < shipping_method.free_threshold
            ):
                shipping_cost = shipping_method.cost
        else:
            shipping_cost = (
                Decimal("0.00")
                if after_coupon >= Decimal("300.00") or after_coupon == Decimal("0.00")
                else Decimal("25.00")
            )

        total = (after_coupon + shipping_cost).quantize(Decimal("0.01"))

        order_number = f"TDV-{random.randint(100000, 999999)}"
        while self.order_repo.get_order_by_identifier(order_number):
            order_number = f"TDV-{random.randint(100000, 999999)}"

        order = Order(
            order_number=order_number,
            user_id=user.id,
            shipping_method_id=shipping_method.id if shipping_method else None,
            coupon_id=coupon.id if coupon else None,
            status=initial_status,
            payment_method=payment_method,
            payment_status=initial_payment_status,
            subtotal=subtotal,
            discount_savings=discount_savings,
            coupon_discount=coupon_discount,
            shipping_cost=shipping_cost,
            total=total,
            shipping_address_snapshot=shipping_addr,
            billing_address_snapshot=billing_addr,
            notes=payload.notes,
        )
        self.db.add(order)
        self.db.flush()

        for oi in order_items_to_create:
            oi.order_id = order.id
            self.db.add(oi)

        self.db.add(
            OrderStatusHistory(
                order_id=order.id,
                status=initial_status,
                note="Order created"
                + (" and confirmed for Cash on Delivery" if is_cod else ", awaiting payment"),
                changed_by=user.id,
            )
        )

        self.db.add(
            Notification(
                user_id=user.id,
                title=f"Order {order_number} {initial_status}",
                message=f"Your order {order_number} totaling ${total} has been registered.",
                category="order",
            )
        )

        if used_db_cart or payload.items:
            for ci in list(cart.items):
                self.db.delete(ci)

        self.db.commit()
        created = self.order_repo.get_order_by_identifier(str(order.id))
        return serialize_order(created)

    def cancel_order(self, user: User, identifier: str, reason: str) -> dict:
        order = self.order_repo.get_order_by_identifier(identifier)
        if not order or order.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Order not found."
            )
        if order.status not in ("Pending", "Confirmed", "Processing"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Orders in status '{order.status}' cannot be cancelled.",
            )

        self._restore_order_inventory(order)
        order.status = "Cancelled"
        self.db.add(
            OrderStatusHistory(
                order_id=order.id,
                status="Cancelled",
                note=reason or "Cancelled by customer",
                changed_by=user.id,
            )
        )
        self.db.add(
            Notification(
                user_id=user.id,
                title=f"Order {order.order_number} Cancelled",
                message=f"Order {order.order_number} has been cancelled.",
                category="order",
            )
        )
        self.db.commit()
        updated = self.order_repo.get_order_by_identifier(str(order.id))
        return serialize_order(updated)

    def request_return(
        self, user: User, identifier: str, payload: ReturnRequestCreate
    ) -> dict:
        order = self.order_repo.get_order_by_identifier(identifier)
        if not order or order.user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Order not found."
            )
        if order.status != "Delivered":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only delivered orders are eligible for return requests.",
            )
        ret = ReturnRequest(
            order_id=order.id,
            user_id=user.id,
            reason=payload.reason,
            status="Requested",
            refund_amount=order.total,
        )
        self.db.add(ret)
        self.db.commit()
        self.db.refresh(ret)
        return {
            "id": str(ret.id),
            "orderId": order.order_number,
            "reason": ret.reason,
            "status": ret.status,
            "refundAmount": float(ret.refund_amount),
        }

    def _restore_order_inventory(self, order: Order) -> None:
        was_paid_or_cod = order.payment_status in ("Paid", "Pending COD")
        for item in order.items:
            if not item.variant_id:
                continue
            inv = self.db.scalar(
                select(Inventory)
                .where(Inventory.variant_id == item.variant_id)
                .with_for_update()
            )
            if not inv:
                continue
            if was_paid_or_cod:
                inv.quantity += item.quantity
            else:
                inv.reserved_quantity = max(0, inv.reserved_quantity - item.quantity)

    def _validate_coupon(self, code: str, subtotal: Decimal) -> Coupon:
        coupon = self.shopping_repo.get_coupon_by_code(code)
        if not coupon or not coupon.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or inactive coupon code.",
            )
        if coupon.expires_at and coupon.expires_at < datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This coupon has expired.",
            )
        if coupon.max_uses is not None and coupon.used_count >= coupon.max_uses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Coupon usage limit reached.",
            )
        if subtotal < coupon.min_order_amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Minimum order of ${coupon.min_order_amount} required for this coupon.",
            )
        return coupon

    @staticmethod
    def _match_variant(
        product,
        variant_id: Optional[str],
        size: Optional[str],
        color: Optional[str],
    ) -> ProductVariant:
        active = [v for v in product.variants if v.is_active]
        if not active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"No active variants for {product.name}.",
            )
        if variant_id:
            try:
                vid = uuid.UUID(variant_id)
                for v in active:
                    if v.id == vid:
                        return v
            except ValueError:
                pass
        for v in active:
            size_ok = not size or v.size.lower() == size.lower()
            color_ok = not color or v.color_name.lower() == color.lower()
            if size_ok and color_ok:
                return v
        return active[0]
