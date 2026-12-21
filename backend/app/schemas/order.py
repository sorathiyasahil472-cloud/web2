from typing import List, Optional
from pydantic import BaseModel, Field


class AddressSnapshotInput(BaseModel):
    fullName: str = Field(..., min_length=2, max_length=120)
    email: Optional[str] = ""
    phone: str = Field(..., min_length=5, max_length=40)
    line1: str = Field(..., min_length=3, max_length=255)
    city: str = Field(..., min_length=2, max_length=120)
    state: Optional[str] = ""
    postalCode: str = Field(..., min_length=2, max_length=30)
    country: str = Field(default="United States", max_length=100)


class OrderItemInput(BaseModel):
    productId: str
    variantId: Optional[str] = None
    size: Optional[str] = None
    color: Optional[str] = None
    quantity: int = Field(..., ge=1, le=99)


class CreateOrderRequest(BaseModel):
    paymentMethod: str = Field(default="Razorpay", max_length=50)
    shippingAddress: AddressSnapshotInput
    billingAddress: Optional[AddressSnapshotInput] = None
    addressId: Optional[str] = None
    shippingMethodCode: str = Field(default="express", max_length=40)
    couponCode: Optional[str] = Field(default=None, max_length=40)
    notes: Optional[str] = Field(default=None, max_length=1000)
    items: Optional[List[OrderItemInput]] = None


class CancelOrderRequest(BaseModel):
    reason: Optional[str] = Field(default="Cancelled by customer", max_length=500)


class ReturnRequestCreate(BaseModel):
    reason: str = Field(..., min_length=5, max_length=1000)


class CreatePaymentOrderRequest(BaseModel):
    order_id: str
    provider: str = Field(default="Razorpay", max_length=40)
    idempotency_key: Optional[str] = Field(default=None, max_length=120)


class VerifyPaymentRequest(BaseModel):
    order_id: str
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str
