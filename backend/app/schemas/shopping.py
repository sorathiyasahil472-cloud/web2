from typing import Optional
from pydantic import BaseModel, Field


class CartItemAddRequest(BaseModel):
    product_id: str
    variant_id: Optional[str] = None
    size: Optional[str] = None
    color: Optional[str] = None
    quantity: int = Field(default=1, ge=1, le=99)


class CartItemUpdateRequest(BaseModel):
    quantity: int = Field(..., ge=1, le=99)


class WishlistAddRequest(BaseModel):
    product_id: str


class MoveWishlistToCartRequest(BaseModel):
    variant_id: Optional[str] = None
    size: Optional[str] = None
    color: Optional[str] = None
    quantity: int = Field(default=1, ge=1, le=99)


class ReviewCreateRequest(BaseModel):
    product_id: str
    rating: int = Field(..., ge=1, le=5)
    title: Optional[str] = Field(default="", max_length=160)
    comment: Optional[str] = Field(default="", max_length=2000)


class CouponValidateRequest(BaseModel):
    code: str = Field(..., min_length=2, max_length=40)
    subtotal: float = Field(default=0, ge=0)
