from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    phone: Optional[str] = Field(default="", max_length=40)
    password: str = Field(..., min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., min_length=10)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=10)
    new_password: str = Field(..., min_length=6, max_length=128)


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(default=None, max_length=40)


class AddressCreateRequest(BaseModel):
    label: str = Field(default="Residence", max_length=80)
    fullName: str = Field(..., min_length=2, max_length=120)
    phone: str = Field(..., min_length=7, max_length=40)
    line1: str = Field(..., min_length=3, max_length=255)
    line2: Optional[str] = Field(default="", max_length=255)
    city: str = Field(..., min_length=2, max_length=120)
    state: Optional[str] = Field(default="", max_length=120)
    postalCode: str = Field(..., min_length=3, max_length=30)
    country: str = Field(default="United States", max_length=100)
    isDefault: bool = False


class AddressUpdateRequest(BaseModel):
    label: Optional[str] = Field(default=None, max_length=80)
    fullName: Optional[str] = Field(default=None, min_length=2, max_length=120)
    phone: Optional[str] = Field(default=None, min_length=7, max_length=40)
    line1: Optional[str] = Field(default=None, min_length=3, max_length=255)
    line2: Optional[str] = Field(default=None, max_length=255)
    city: Optional[str] = Field(default=None, min_length=2, max_length=120)
    state: Optional[str] = Field(default=None, max_length=120)
    postalCode: Optional[str] = Field(default=None, min_length=3, max_length=30)
    country: Optional[str] = Field(default=None, max_length=100)
    isDefault: Optional[bool] = None
