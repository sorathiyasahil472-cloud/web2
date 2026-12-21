from decimal import Decimal
from typing import List, Optional
from pydantic import BaseModel, Field


class BrandCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    slug: Optional[str] = Field(default=None, max_length=140)
    monogram: Optional[str] = Field(default=None, max_length=20)
    origin: Optional[str] = Field(default="", max_length=120)
    founded: Optional[str] = Field(default="", max_length=20)
    tagline: Optional[str] = Field(default="", max_length=255)
    description: Optional[str] = ""
    logo_url: Optional[str] = Field(default="", max_length=512)
    card_image_url: Optional[str] = Field(default="", max_length=512)
    banner_image_url: Optional[str] = Field(default="", max_length=512)
    collections: List[str] = Field(default_factory=list)
    featured: bool = True
    is_active: bool = True


class BrandUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    monogram: Optional[str] = Field(default=None, max_length=20)
    origin: Optional[str] = Field(default=None, max_length=120)
    founded: Optional[str] = Field(default=None, max_length=20)
    tagline: Optional[str] = Field(default=None, max_length=255)
    description: Optional[str] = None
    logo_url: Optional[str] = Field(default=None, max_length=512)
    card_image_url: Optional[str] = Field(default=None, max_length=512)
    banner_image_url: Optional[str] = Field(default=None, max_length=512)
    collections: Optional[List[str]] = None
    featured: Optional[bool] = None
    is_active: Optional[bool] = None


class CategoryCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    slug: Optional[str] = Field(default=None, max_length=140)
    subtitle: Optional[str] = Field(default="", max_length=255)
    image_url: Optional[str] = Field(default="", max_length=512)
    is_active: bool = True


class CategoryUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    subtitle: Optional[str] = Field(default=None, max_length=255)
    image_url: Optional[str] = Field(default=None, max_length=512)
    is_active: Optional[bool] = None


class VariantInput(BaseModel):
    sku: str = Field(..., min_length=2, max_length=100)
    size: str = Field(..., min_length=1, max_length=40)
    color_name: str = Field(..., min_length=1, max_length=80)
    color_hex: str = Field(default="#111111", max_length=20)
    price_override: Optional[Decimal] = Field(default=None, ge=0)
    stock_quantity: int = Field(default=10, ge=0)


class SpecificationInput(BaseModel):
    label: str
    value: str


class ProductCreateRequest(BaseModel):
    code: Optional[str] = Field(default=None, max_length=64)
    slug: Optional[str] = Field(default=None, max_length=200)
    sku: str = Field(..., min_length=2, max_length=80)
    name: str = Field(..., min_length=2, max_length=220)
    brand_id: str
    category_id: str
    description: str = ""
    regular_price: Decimal = Field(..., ge=0)
    discount_price: Optional[Decimal] = Field(default=None, ge=0)
    discount_percent: int = Field(default=0, ge=0, le=100)
    status: str = Field(default="active", max_length=40)
    is_featured: bool = False
    is_trending: bool = False
    is_new_arrival: bool = False
    is_best_seller: bool = False
    popularity: int = Field(default=50, ge=0)
    collection_name: Optional[str] = Field(default="", max_length=120)
    specifications: List[SpecificationInput] = Field(default_factory=list)
    images: List[str] = Field(default_factory=list)
    variants: List[VariantInput] = Field(..., min_length=1)


class ProductUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=220)
    brand_id: Optional[str] = None
    category_id: Optional[str] = None
    description: Optional[str] = None
    regular_price: Optional[Decimal] = Field(default=None, ge=0)
    discount_price: Optional[Decimal] = Field(default=None, ge=0)
    discount_percent: Optional[int] = Field(default=None, ge=0, le=100)
    status: Optional[str] = Field(default=None, max_length=40)
    is_featured: Optional[bool] = None
    is_trending: Optional[bool] = None
    is_new_arrival: Optional[bool] = None
    is_best_seller: Optional[bool] = None
    popularity: Optional[int] = Field(default=None, ge=0)
    collection_name: Optional[str] = Field(default=None, max_length=120)
    specifications: Optional[List[SpecificationInput]] = None
    images: Optional[List[str]] = None
