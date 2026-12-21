from typing import List, Optional
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.features import Coupon, Review
from app.models.product import Product, ProductVariant
from app.models.shopping import Cart, CartItem, Wishlist, WishlistItem


class ShoppingRepository:
    """Repository for Cart, Wishlist, Review, and Coupon operations."""

    def __init__(self, db: Session):
        self.db = db

    def get_or_create_cart(self, user_id: uuid.UUID) -> Cart:
        cart = self.db.scalar(
            select(Cart)
            .options(
                selectinload(Cart.items)
                .selectinload(CartItem.product)
                .selectinload(Product.brand),
                selectinload(Cart.items)
                .selectinload(CartItem.product)
                .selectinload(Product.images),
                selectinload(Cart.items)
                .selectinload(CartItem.variant)
                .selectinload(ProductVariant.inventory),
            )
            .where(Cart.user_id == user_id)
        )
        if not cart:
            cart = Cart(user_id=user_id)
            self.db.add(cart)
            self.db.flush()
            self.db.refresh(cart)
        return cart

    def get_or_create_wishlist(self, user_id: uuid.UUID) -> Wishlist:
        wishlist = self.db.scalar(
            select(Wishlist)
            .options(
                selectinload(Wishlist.items)
                .selectinload(WishlistItem.product)
                .selectinload(Product.brand),
                selectinload(Wishlist.items)
                .selectinload(WishlistItem.product)
                .selectinload(Product.category),
                selectinload(Wishlist.items)
                .selectinload(WishlistItem.product)
                .selectinload(Product.images),
                selectinload(Wishlist.items)
                .selectinload(WishlistItem.product)
                .selectinload(Product.variants)
                .selectinload(ProductVariant.inventory),
            )
            .where(Wishlist.user_id == user_id)
        )
        if not wishlist:
            wishlist = Wishlist(user_id=user_id)
            self.db.add(wishlist)
            self.db.flush()
            self.db.refresh(wishlist)
        return wishlist

    def get_coupon_by_code(self, code: str) -> Optional[Coupon]:
        return self.db.scalar(
            select(Coupon).where(Coupon.code == code.strip().upper())
        )

    def list_product_reviews(self, product_id: uuid.UUID) -> List[Review]:
        return list(
            self.db.scalars(
                select(Review)
                .options(selectinload(Review.user))
                .where(Review.product_id == product_id)
                .order_by(Review.created_at.desc())
            ).all()
        )
