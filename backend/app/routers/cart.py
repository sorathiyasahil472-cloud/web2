import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.connection import get_db
from app.models.user import User
from app.schemas.shopping import CartItemAddRequest, CartItemUpdateRequest
from app.services.cart_service import CartService

router = APIRouter(prefix="/cart", tags=["Shopping Cart"])


@router.get("")
def get_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the authenticated user's persistent cart and server-calculated totals."""
    return CartService(db).get_cart(current_user)


@router.post("/items", status_code=status.HTTP_201_CREATED)
def add_to_cart(
    payload: CartItemAddRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Add a product variant to the authenticated user's cart after stock check."""
    return CartService(db).add_item(current_user, payload)


@router.patch("/items/{item_id}")
def update_cart_item(
    item_id: uuid.UUID,
    payload: CartItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update quantity of a cart line item after verifying variant stock."""
    return CartService(db).update_item(current_user, item_id, payload)


@router.delete("/items/{item_id}")
def remove_cart_item(
    item_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Remove an item from the cart."""
    return CartService(db).remove_item(current_user, item_id)


@router.delete("")
def clear_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Clear all items from the user's cart."""
    return CartService(db).clear_cart(current_user)
