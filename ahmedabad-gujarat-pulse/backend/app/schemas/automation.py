"""Pydantic schemas for the Automated News Management System."""

from typing import Optional
from pydantic import BaseModel, Field, field_validator

from app.utils.url_safety import validate_external_http_url


class AutomationSettingsUpdateRequest(BaseModel):
    publishing_mode: Optional[str] = Field(
        default=None,
        pattern="^(automatic|manual_approval|manual_only)$",
    )
    global_fetch_interval_minutes: Optional[int] = Field(default=None, ge=10, le=1440)
    ai_summary_enabled: Optional[bool] = None
    max_articles_per_fetch: Optional[int] = Field(default=None, ge=1, le=50)


class NewsSourceCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=160)
    source_type: str = Field(default="rss", pattern="^(rss|api)$")
    feed_url: str = Field(..., min_length=8, max_length=768)
    api_key_env_var: Optional[str] = Field(default=None, max_length=120)
    default_category_id: Optional[str] = None
    default_location_id: Optional[str] = None
    fetch_interval_minutes: int = Field(default=45, ge=15, le=1440)
    is_enabled: bool = True
    is_trusted_auto_publish: bool = True
    attribution_label: Optional[str] = Field(default=None, max_length=200)

    @field_validator("feed_url")
    @classmethod
    def check_url(cls, value: str) -> str:
        return validate_external_http_url(value)


class NewsSourceUpdateRequest(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=160)
    source_type: Optional[str] = Field(default=None, pattern="^(rss|api)$")
    feed_url: Optional[str] = Field(default=None, min_length=8, max_length=768)
    api_key_env_var: Optional[str] = Field(default=None, max_length=120)
    default_category_id: Optional[str] = None
    default_location_id: Optional[str] = None
    fetch_interval_minutes: Optional[int] = Field(default=None, ge=15, le=1440)
    is_enabled: Optional[bool] = None
    is_trusted_auto_publish: Optional[bool] = None
    attribution_label: Optional[str] = Field(default=None, max_length=200)

    @field_validator("feed_url")
    @classmethod
    def check_url(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        return validate_external_http_url(value)


class TriggerFetchRequest(BaseModel):
    source_id: Optional[str] = None
