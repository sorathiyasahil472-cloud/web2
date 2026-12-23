from datetime import date, datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field


class TranslationInput(BaseModel):
    title: str = Field(..., min_length=2, max_length=320)
    short_description: str = ""
    content_paragraphs: List[str] = Field(default_factory=list)


class ArticleCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=280)
    slug: Optional[str] = Field(default=None, max_length=280)
    short_description: str = ""
    content: str = ""
    featured_image: Optional[str] = Field(default="", max_length=512)
    image_caption: Optional[str] = Field(default="", max_length=400)
    category_id: str
    location_id: str
    sub_topic: Optional[str] = Field(default="", max_length=80)
    reading_time: int = Field(default=4, ge=1, le=60)
    language: str = Field(default="en", pattern="^(en|gu|hinglish)$")
    status: str = Field(
        default="Draft",
        pattern="^(Draft|Pending Review|Approved|Published|Rejected|Archived|Scheduled)$",
    )
    is_breaking: bool = False
    is_featured: bool = False
    hero_rank: Optional[int] = Field(default=None, ge=1)
    scheduled_for: Optional[datetime] = None
    published_at: Optional[datetime] = None
    author_name: Optional[str] = Field(default=None, max_length=140)
    source_name: Optional[str] = Field(default=None, max_length=160)
    source_url: Optional[str] = Field(default=None, max_length=768)
    seo_title: Optional[str] = Field(default=None, max_length=320)
    seo_description: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    translations: Dict[str, TranslationInput] = Field(default_factory=dict)


class ArticleUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=280)
    short_description: Optional[str] = None
    content: Optional[str] = None
    featured_image: Optional[str] = Field(default=None, max_length=512)
    image_caption: Optional[str] = Field(default=None, max_length=400)
    category_id: Optional[str] = None
    location_id: Optional[str] = None
    sub_topic: Optional[str] = Field(default=None, max_length=80)
    reading_time: Optional[int] = Field(default=None, ge=1, le=60)
    language: Optional[str] = Field(default=None, pattern="^(en|gu|hinglish)$")
    is_breaking: Optional[bool] = None
    is_featured: Optional[bool] = None
    hero_rank: Optional[int] = Field(default=None, ge=1)
    published_at: Optional[datetime] = None
    author_name: Optional[str] = Field(default=None, max_length=140)
    source_name: Optional[str] = Field(default=None, max_length=160)
    source_url: Optional[str] = Field(default=None, max_length=768)
    seo_title: Optional[str] = Field(default=None, max_length=320)
    seo_description: Optional[str] = None
    tags: Optional[List[str]] = None
    translations: Optional[Dict[str, TranslationInput]] = None


class ArticleScheduleRequest(BaseModel):
    scheduled_for: datetime


class CategoryCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    slug: Optional[str] = Field(default=None, max_length=120)
    description: Optional[str] = ""
    parent_id: Optional[str] = None
    is_active: bool = True


class CategoryUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    description: Optional[str] = None
    parent_id: Optional[str] = None
    is_active: Optional[bool] = None


class EventCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=220)
    description: str = ""
    event_type: str = Field(default="Cultural", max_length=60)
    location_id: str
    venue: str = Field(..., min_length=2, max_length=220)
    event_date: date
    event_time: str = Field(default="", max_length=80)
    price_label: str = Field(default="Free", max_length=120)
    ticket_url: Optional[str] = Field(default="", max_length=512)
    image: Optional[str] = Field(default="", max_length=512)
    category_id: Optional[str] = None
    status: str = Field(default="Published", max_length=40)


class EventUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=220)
    description: Optional[str] = None
    event_type: Optional[str] = Field(default=None, max_length=60)
    location_id: Optional[str] = None
    venue: Optional[str] = Field(default=None, max_length=220)
    event_date: Optional[date] = None
    event_time: Optional[str] = Field(default=None, max_length=80)
    price_label: Optional[str] = Field(default=None, max_length=120)
    ticket_url: Optional[str] = Field(default=None, max_length=512)
    image: Optional[str] = Field(default=None, max_length=512)
    status: Optional[str] = Field(default=None, max_length=40)


class BusinessCreateRequest(BaseModel):
    business_name: str = Field(..., min_length=2, max_length=180)
    description: str = ""
    category: str = Field(..., min_length=2, max_length=80)
    neighborhood: Optional[str] = Field(default="", max_length=140)
    specialty: Optional[str] = Field(default="", max_length=220)
    price_for_two: Optional[str] = Field(default="", max_length=60)
    rating: Optional[str] = Field(default="4.7", max_length=16)
    badge: Optional[str] = Field(default="", max_length=60)
    address: str = Field(default="", max_length=255)
    city: str = Field(default="Ahmedabad", max_length=100)
    contact: Optional[str] = Field(default="", max_length=80)
    website: Optional[str] = Field(default="", max_length=255)
    image: Optional[str] = Field(default="", max_length=512)
    status: str = Field(default="Active", max_length=40)


class BusinessUpdateRequest(BaseModel):
    business_name: Optional[str] = Field(default=None, min_length=2, max_length=180)
    description: Optional[str] = None
    category: Optional[str] = Field(default=None, max_length=80)
    neighborhood: Optional[str] = Field(default=None, max_length=140)
    specialty: Optional[str] = Field(default=None, max_length=220)
    price_for_two: Optional[str] = Field(default=None, max_length=60)
    rating: Optional[str] = Field(default=None, max_length=16)
    badge: Optional[str] = Field(default=None, max_length=60)
    address: Optional[str] = Field(default=None, max_length=255)
    city: Optional[str] = Field(default=None, max_length=100)
    contact: Optional[str] = Field(default=None, max_length=80)
    website: Optional[str] = Field(default=None, max_length=255)
    image: Optional[str] = Field(default=None, max_length=512)
    status: Optional[str] = Field(default=None, max_length=40)


class BookmarkRequest(BaseModel):
    article_id: str


class NewsletterSubscribeRequest(BaseModel):
    email: EmailStr


class AdvertisementCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=180)
    advertiser_name: str = Field(..., min_length=2, max_length=140)
    image: Optional[str] = Field(default="", max_length=512)
    target_url: str = Field(..., min_length=4, max_length=512)
    placement: str = Field(default="sidebar", max_length=60)
    start_date: date
    end_date: date
    status: str = Field(default="Active", max_length=40)
