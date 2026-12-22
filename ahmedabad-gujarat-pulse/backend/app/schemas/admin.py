from typing import Optional
from pydantic import BaseModel, Field


class AdminUserUpdateRequest(BaseModel):
    is_active: Optional[bool] = None
    role_name: Optional[str] = Field(
        default=None,
        pattern="^(Super Admin|Admin|Editor|Journalist|Content Manager|Reader)$",
    )
    city: Optional[str] = Field(default=None, max_length=80)


class EditorialDecisionRequest(BaseModel):
    note: Optional[str] = Field(default="", max_length=500)
