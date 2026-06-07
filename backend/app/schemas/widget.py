"""Widget Pydantic schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class WidgetCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    widget_type: str = "inline"

class WidgetUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None

class WidgetResponse(BaseModel):
    id: int
    organization_id: int
    name: str
    widget_type: str
    api_key: str
    is_active: bool
    domains: List[str] = []
    settings: Optional[dict] = None
    created_at: datetime

    class Config:
        from_attributes = True

class WidgetSettingsUpdate(BaseModel):
    theme: Optional[str] = None
    primary_color: Optional[str] = None
    text_color: Optional[str] = None
    background_color: Optional[str] = None
    border_radius: Optional[int] = None
    font_family: Optional[str] = None
    show_rating: Optional[bool] = None
    show_date: Optional[bool] = None
    show_author: Optional[bool] = None
    show_avatar: Optional[bool] = None
    show_helpful: Optional[bool] = None
    show_reply: Optional[bool] = None
    max_reviews: Optional[int] = None
    sort_by: Optional[str] = None
    min_rating_filter: Optional[int] = None
    require_approval: Optional[bool] = None
    auto_moderation: Optional[bool] = None
    email_notifications: Optional[bool] = None
    custom_css: Optional[str] = None
    custom_js: Optional[str] = None
    header_text: Optional[str] = None
    submit_button_text: Optional[str] = None
    success_message: Optional[str] = None

class WidgetSettingsResponse(WidgetSettingsUpdate):
    widget_id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class WidgetPublicResponse(BaseModel):
    id: int
    name: str
    widget_type: str
    settings: dict
    reviews: List[dict] = []
    total_reviews: int = 0
    avg_rating: float = 0
