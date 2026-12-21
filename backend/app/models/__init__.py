"""SQLAlchemy 2.0 ORM models for all 24 THE DRIP VAULT tables."""

from app.models.brand import Brand, BrandCategory
from app.models.features import (
    Coupon,
    Notification,
    ReturnRequest,
    Review,
    ShippingMethod,
)
from app.models.order import Order, OrderItem, OrderStatusHistory
from app.models.payment import Payment, PaymentTransaction
from app.models.product import (
    Category,
    Inventory,
    Product,
    ProductImage,
    ProductVariant,
)
from app.models.shopping import Cart, CartItem, Wishlist, WishlistItem
from app.models.user import User, UserAddress, UserRole

__all__ = [
    "UserRole",
    "User",
    "UserAddress",
    "Brand",
    "BrandCategory",
    "Category",
    "Product",
    "ProductVariant",
    "ProductImage",
    "Inventory",
    "Cart",
    "CartItem",
    "Wishlist",
    "WishlistItem",
    "Order",
    "OrderItem",
    "OrderStatusHistory",
    "Payment",
    "PaymentTransaction",
    "Coupon",
    "Review",
    "Notification",
    "ReturnRequest",
    "ShippingMethod",
]
