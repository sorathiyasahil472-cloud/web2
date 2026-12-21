from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.shopping import WishlistItem
from app.models.user import User
from app.repositories.catalog_repo import CatalogRepository
from app.repositories.shopping_repo import ShoppingRepository
from app.schemas.shopping import CartItemAddRequest, MoveWishlistToCartRequest
from app.services.cart_service import CartService
from app.utils.serializers import serialize_wishlist


class WishlistService:
    """Persistent user wishlist management preventing duplicates."""

    def __init__(self, db: Session):
        self.db = db
        self.shopping_repo = ShoppingRepository(db)
        self.catalog_repo = CatalogRepository(db)

    def get_wishlist(self, user: User) -> dict:
        wishlist = self.shopping_repo.get_or_create_wishlist(user.id)
        self.db.commit()
        wishlist = self.shopping_repo.get_or_create_wishlist(user.id)
        return serialize_wishlist(wishlist)

    def add_item(self, user: User, product_id: str) -> dict:
        product = self.catalog_repo.get_product_by_identifier(product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Product not found."
            )
        wishlist = self.shopping_repo.get_or_create_wishlist(user.id)
        already_saved = any(wi.product_id == product.id for wi in wishlist.items)
        if not already_saved:
            self.db.add(WishlistItem(wishlist_id=wishlist.id, product_id=product.id))
            self.db.commit()
        refreshed = self.shopping_repo.get_or_create_wishlist(user.id)
        return serialize_wishlist(refreshed)

    def remove_item(self, user: User, product_id: str) -> dict:
        product = self.catalog_repo.get_product_by_identifier(product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Product not found."
            )
        wishlist = self.shopping_repo.get_or_create_wishlist(user.id)
        item = next((wi for wi in wishlist.items if wi.product_id == product.id), None)
        if item:
            self.db.delete(item)
            self.db.commit()
        refreshed = self.shopping_repo.get_or_create_wishlist(user.id)
        return serialize_wishlist(refreshed)

    def move_to_cart(
        self, user: User, product_id: str, payload: MoveWishlistToCartRequest
    ) -> dict:
        cart_service = CartService(self.db)
        cart_result = cart_service.add_item(
            user,
            CartItemAddRequest(
                product_id=product_id,
                variant_id=payload.variant_id,
                size=payload.size,
                color=payload.color,
                quantity=payload.quantity,
            ),
        )
        wishlist_result = self.remove_item(user, product_id)
        return {"cart": cart_result, "wishlist": wishlist_result}
