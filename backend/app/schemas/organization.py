"""Organization Pydantic schemas."""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime

class OrganizationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=255, pattern=r"^[a-z0-9-]+$")
    description: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None

class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    logo_url: Optional[str] = None
    industry: Optional[str] = None
    settings: Optional[str] = None

class OrganizationResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str]
    website: Optional[str]
    logo_url: Optional[str]
    industry: Optional[str]
    plan: str
    is_active: bool
    member_count: int = 0
    review_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True

class OrganizationMemberInvite(BaseModel):
    email: str
    role: str = "member"

class OrganizationMemberResponse(BaseModel):
    id: int
    user_id: int
    organization_id: int
    role: str
    full_name: Optional[str]
    email: Optional[str]
    joined_at: datetime

class OrganizationSettings(BaseModel):
    default_widget_id: Optional[int] = None
    auto_approve_reviews: bool = False
    email_on_new_review: bool = True
    email_on_negative_review: bool = True
    weekly_digest: bool = True
    custom_domain: Optional[str] = None
