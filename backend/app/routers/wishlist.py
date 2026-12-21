from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.schemas.shopping import MoveWishlistToCartRequest, WishlistAddRequest
from app.services.wishlist_service import WishlistService

router = APIRouter(prefix="/wishlist", tags=["Wishlist"])


@router.get("")
def get_wishlist(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the authenticated user's wishlist."""
    return WishlistService(db).get_wishlist(current_user)


@router.post("/items", status_code=status.HTTP_201_CREATED)
def add_to_wishlist(
    payload: WishlistAddRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Add a product to the user's wishlist (idempotent duplicate prevention)."""
    return WishlistService(db).add_item(current_user, payload.product_id)


@router.delete("/items/{product_id}")
def remove_from_wishlist(
    product_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Remove a product from the user's wishlist."""
    return WishlistService(db).remove_item(current_user, product_id)


@router.post("/items/{product_id}/move-to-cart")
def move_wishlist_to_cart(
    product_id: str,
    payload: MoveWishlistToCartRequest = MoveWishlistToCartRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Move a wishlist product into the user's shopping cart."""
    return WishlistService(db).move_to_cart(current_user, product_id, payload)
