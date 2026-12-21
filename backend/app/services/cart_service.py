import uuid

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.product import ProductVariant
from app.models.shopping import CartItem
from app.models.user import User
from app.repositories.catalog_repo import CatalogRepository
from app.repositories.shopping_repo import ShoppingRepository
from app.schemas.shopping import CartItemAddRequest, CartItemUpdateRequest
from app.utils.serializers import serialize_cart


class CartService:
    """Persistent user shopping cart service with variant stock checks."""

    def __init__(self, db: Session):
        self.db = db
        self.shopping_repo = ShoppingRepository(db)
        self.catalog_repo = CatalogRepository(db)

    def get_cart(self, user: User) -> dict:
        cart = self.shopping_repo.get_or_create_cart(user.id)
        self.db.commit()
        cart = self.shopping_repo.get_or_create_cart(user.id)
        return serialize_cart(cart)

    def add_item(self, user: User, payload: CartItemAddRequest) -> dict:
        product = self.catalog_repo.get_product_by_identifier(payload.product_id)
        if not product or product.status != "active":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product is unavailable.",
            )

        variant = self._resolve_variant(product, payload)
        available = (
            max(0, variant.inventory.quantity - variant.inventory.reserved_quantity)
            if variant.inventory
            else 0
        )
        if available <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Selected product variant is out of stock.",
            )

        cart = self.shopping_repo.get_or_create_cart(user.id)
        existing = next(
            (item for item in cart.items if item.variant_id == variant.id), None
        )
        new_qty = (existing.quantity if existing else 0) + payload.quantity
        if new_qty > available:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Only {available} unit(s) available for this variant.",
            )

        if existing:
            existing.quantity = new_qty
        else:
            self.db.add(
                CartItem(
                    cart_id=cart.id,
                    product_id=product.id,
                    variant_id=variant.id,
                    quantity=payload.quantity,
                )
            )

        self.db.commit()
        refreshed = self.shopping_repo.get_or_create_cart(user.id)
        return serialize_cart(refreshed)

    def update_item(
        self, user: User, item_id: uuid.UUID, payload: CartItemUpdateRequest
    ) -> dict:
        cart = self.shopping_repo.get_or_create_cart(user.id)
        item = next((i for i in cart.items if i.id == item_id), None)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found."
            )

        available = (
            max(
                0,
                item.variant.inventory.quantity - item.variant.inventory.reserved_quantity,
            )
            if item.variant and item.variant.inventory
            else 0
        )
        if payload.quantity > available:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Only {available} unit(s) available for this variant.",
            )

        item.quantity = payload.quantity
        self.db.commit()
        refreshed = self.shopping_repo.get_or_create_cart(user.id)
        return serialize_cart(refreshed)

    def remove_item(self, user: User, item_id: uuid.UUID) -> dict:
        cart = self.shopping_repo.get_or_create_cart(user.id)
        item = next((i for i in cart.items if i.id == item_id), None)
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Cart item not found."
            )
        self.db.delete(item)
        self.db.commit()
        refreshed = self.shopping_repo.get_or_create_cart(user.id)
        return serialize_cart(refreshed)

    def clear_cart(self, user: User) -> dict:
        cart = self.shopping_repo.get_or_create_cart(user.id)
        for item in list(cart.items):
            self.db.delete(item)
        self.db.commit()
        refreshed = self.shopping_repo.get_or_create_cart(user.id)
        return serialize_cart(refreshed)

    @staticmethod
    def _resolve_variant(product, payload: CartItemAddRequest) -> ProductVariant:
        active_variants = [v for v in product.variants if v.is_active]
        if not active_variants:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No active variants exist for this product.",
            )
        if payload.variant_id:
            try:
                vid = uuid.UUID(payload.variant_id)
                for v in active_variants:
                    if v.id == vid:
                        return v
            except ValueError:
                pass

        for v in active_variants:
            size_ok = not payload.size or v.size.lower() == payload.size.lower()
            color_ok = (
                not payload.color or v.color_name.lower() == payload.color.lower()
            )
            if size_ok and color_ok:
                return v

        return active_variants[0]
