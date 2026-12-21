from decimal import Decimal
from typing import List
import uuid

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.brand import Brand
from app.models.features import Coupon, Notification, ReturnRequest
from app.models.order import Order, OrderStatusHistory
from app.models.product import Inventory, Product
from app.models.user import User, UserRole
from app.repositories.order_repo import OrderRepository
from app.repositories.user_repo import UserRepository
from app.schemas.admin import (
    AdminCouponCreateRequest,
    AdminInventoryUpdateRequest,
    AdminOrderStatusUpdateRequest,
    AdminReturnUpdateRequest,
    AdminUserUpdateRequest,
)
from app.services.order_service import VALID_ORDER_STATUSES
from app.utils.serializers import serialize_order, serialize_user


class AdminService:
    """Admin dashboard analytics, inventory, customer, order, coupon, and return management."""

    def __init__(self, db: Session):
        self.db = db
        self.order_repo = OrderRepository(db)
        self.user_repo = UserRepository(db)

    def get_dashboard_stats(self) -> dict:
        customer_role = self.user_repo.get_role_by_name("Customer")
        total_customers = int(
            self.db.scalar(
                select(func.count(User.id)).where(
                    User.role_id == customer_role.id
                )
                if customer_role
                else select(func.count(User.id))
            )
            or 0
        )
        total_products = int(
            self.db.scalar(
                select(func.count(Product.id)).where(Product.status != "archived")
            )
            or 0
        )
        total_brands = int(
            self.db.scalar(
                select(func.count(Brand.id)).where(Brand.is_active.is_(True))
            )
            or 0
        )
        total_orders = int(self.db.scalar(select(func.count(Order.id))) or 0)
        total_revenue = float(
            self.db.scalar(
                select(func.coalesce(func.sum(Order.total), 0)).where(
                    Order.status != "Cancelled"
                )
            )
            or 0
        )
        low_stock_variants = int(
            self.db.scalar(
                select(func.count(Inventory.id)).where(
                    (Inventory.quantity - Inventory.reserved_quantity)
                    <= Inventory.low_stock_threshold
                )
            )
            or 0
        )
        recent_orders = [
            serialize_order(o) for o in self.order_repo.list_all_orders(limit=10)
        ]
        return {
            "totalCustomers": total_customers,
            "totalProducts": total_products,
            "totalBrands": total_brands,
            "totalOrders": total_orders,
            "totalRevenue": total_revenue,
            "lowStockVariants": low_stock_variants,
            "recentOrders": recent_orders,
        }

    def get_sales_report(self) -> dict:
        rows = self.db.execute(
            select(
                Order.status,
                func.count(Order.id).label("order_count"),
                func.coalesce(func.sum(Order.total), 0).label("revenue"),
            ).group_by(Order.status)
        ).all()
        by_status = [
            {
                "status": row.status,
                "orderCount": int(row.order_count),
                "revenue": float(row.revenue),
            }
            for row in rows
        ]
        return {"byStatus": by_status}

    def list_orders(self, skip: int = 0, limit: int = 50) -> List[dict]:
        return [
            serialize_order(o)
            for o in self.order_repo.list_all_orders(skip=skip, limit=limit)
        ]

    def update_order_status(
        self,
        admin_user: User,
        identifier: str,
        payload: AdminOrderStatusUpdateRequest,
    ) -> dict:
        if payload.status not in VALID_ORDER_STATUSES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid order status. Allowed: {VALID_ORDER_STATUSES}",
            )
        order = self.order_repo.get_order_by_identifier(identifier)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Order not found."
            )
        order.status = payload.status
        self.db.add(
            OrderStatusHistory(
                order_id=order.id,
                status=payload.status,
                note=payload.note or f"Updated to {payload.status}",
                changed_by=admin_user.id,
            )
        )
        self.db.add(
            Notification(
                user_id=order.user_id,
                title=f"Order {order.order_number} Update",
                message=f"Your order status is now {payload.status}.",
                category="order",
            )
        )
        self.db.commit()
        updated = self.order_repo.get_order_by_identifier(str(order.id))
        return serialize_order(updated)

    def list_customers(self, skip: int = 0, limit: int = 50) -> List[dict]:
        return [serialize_user(u) for u in self.user_repo.list_users(skip=skip, limit=limit)]

    def update_customer(
        self, user_id: uuid.UUID, payload: AdminUserUpdateRequest
    ) -> dict:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
            )
        if payload.is_active is not None:
            user.is_active = payload.is_active
        if payload.tier is not None:
            user.tier = payload.tier
        if payload.role_name is not None:
            role = self.user_repo.ensure_role(payload.role_name)
            user.role_id = role.id
        self.db.commit()
        return serialize_user(self.user_repo.get_by_id(user.id))

    def list_inventory(self) -> List[dict]:
        rows = self.db.scalars(select(Inventory)).all()
        result = []
        for inv in rows:
            variant = inv.variant
            product = variant.product if variant else None
            result.append(
                {
                    "inventoryId": str(inv.id),
                    "variantId": str(inv.variant_id),
                    "sku": variant.sku if variant else "",
                    "productId": product.code if product else "",
                    "productName": product.name if product else "",
                    "size": variant.size if variant else "",
                    "color": variant.color_name if variant else "",
                    "quantity": inv.quantity,
                    "reservedQuantity": inv.reserved_quantity,
                    "available": max(0, inv.quantity - inv.reserved_quantity),
                    "lowStockThreshold": inv.low_stock_threshold,
                }
            )
        return result

    def update_inventory(
        self, variant_id: uuid.UUID, payload: AdminInventoryUpdateRequest
    ) -> dict:
        inv = self.db.scalar(
            select(Inventory).where(Inventory.variant_id == variant_id)
        )
        if not inv:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory record not found.",
            )
        inv.quantity = payload.quantity
        if payload.low_stock_threshold is not None:
            inv.low_stock_threshold = payload.low_stock_threshold
        self.db.commit()
        self.db.refresh(inv)
        return {
            "variantId": str(inv.variant_id),
            "quantity": inv.quantity,
            "reservedQuantity": inv.reserved_quantity,
            "available": max(0, inv.quantity - inv.reserved_quantity),
        }

    def list_coupons(self) -> List[dict]:
        coupons = self.db.scalars(select(Coupon).order_by(Coupon.created_at.desc())).all()
        return [
            {
                "id": str(c.id),
                "code": c.code,
                "description": c.description or "",
                "discountType": c.discount_type,
                "discountValue": float(c.discount_value),
                "minOrderAmount": float(c.min_order_amount),
                "maxUses": c.max_uses,
                "usedCount": c.used_count,
                "isActive": c.is_active,
            }
            for c in coupons
        ]

    def create_coupon(self, payload: AdminCouponCreateRequest) -> dict:
        code = payload.code.strip().upper()
        if self.db.scalar(select(Coupon).where(Coupon.code == code)):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Coupon code already exists.",
            )
        coupon = Coupon(
            code=code,
            description=payload.description,
            discount_type=payload.discount_type,
            discount_value=payload.discount_value,
            min_order_amount=payload.min_order_amount,
            max_uses=payload.max_uses,
            expires_at=payload.expires_at,
            is_active=payload.is_active,
        )
        self.db.add(coupon)
        self.db.commit()
        self.db.refresh(coupon)
        return {
            "id": str(coupon.id),
            "code": coupon.code,
            "discountType": coupon.discount_type,
            "discountValue": float(coupon.discount_value),
            "isActive": coupon.is_active,
        }

    def list_returns(self) -> List[dict]:
        returns = self.db.scalars(
            select(ReturnRequest).order_by(ReturnRequest.created_at.desc())
        ).all()
        return [
            {
                "id": str(r.id),
                "orderId": str(r.order_id),
                "userId": str(r.user_id),
                "reason": r.reason,
                "status": r.status,
                "refundAmount": float(r.refund_amount),
                "adminNote": r.admin_note or "",
            }
            for r in returns
        ]

    def update_return(
        self, return_id: uuid.UUID, payload: AdminReturnUpdateRequest
    ) -> dict:
        ret = self.db.scalar(
            select(ReturnRequest).where(ReturnRequest.id == return_id)
        )
        if not ret:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Return request not found.",
            )
        ret.status = payload.status
        if payload.refund_amount is not None:
            ret.refund_amount = payload.refund_amount
        if payload.admin_note is not None:
            ret.admin_note = payload.admin_note
        self.db.commit()
        return {
            "id": str(ret.id),
            "status": ret.status,
            "refundAmount": float(ret.refund_amount),
        }
