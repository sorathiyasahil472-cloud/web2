from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field


class AdminOrderStatusUpdateRequest(BaseModel):
    status: str = Field(..., max_length=40)
    note: Optional[str] = Field(default="", max_length=255)


class AdminInventoryUpdateRequest(BaseModel):
    quantity: int = Field(..., ge=0)
    low_stock_threshold: Optional[int] = Field(default=None, ge=0)


class AdminCouponCreateRequest(BaseModel):
    code: str = Field(..., min_length=2, max_length=40)
    description: Optional[str] = Field(default="", max_length=255)
    discount_type: str = Field(default="percentage", pattern="^(percentage|fixed)$")
    discount_value: Decimal = Field(..., ge=0)
    min_order_amount: Decimal = Field(default=Decimal("0.00"), ge=0)
    max_uses: Optional[int] = Field(default=None, ge=1)
    expires_at: Optional[datetime] = None
    is_active: bool = True


class AdminReturnUpdateRequest(BaseModel):
    status: str = Field(..., pattern="^(Requested|Approved|Rejected|Refunded)$")
    refund_amount: Optional[Decimal] = Field(default=None, ge=0)
    admin_note: Optional[str] = Field(default="", max_length=500)


class AdminUserUpdateRequest(BaseModel):
    is_active: Optional[bool] = None
    role_name: Optional[str] = Field(default=None, pattern="^(Customer|Admin|Super Admin)$")
    tier: Optional[str] = Field(default=None, max_length=80)
