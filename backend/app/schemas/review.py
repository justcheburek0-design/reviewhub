"""Review Pydantic schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class ReviewCreate(BaseModel):
    rating: float = Field(..., ge=1, le=5)
    title: Optional[str] = Field(None, max_length=500)
    content: str = Field(..., min_length=1, max_length=5000)
    author_name: Optional[str] = Field(None, max_length=255)
    author_email: Optional[str] = None
    is_anonymous: bool = False
    tags: List[str] = []
    metadata: Optional[Dict[str, Any]] = None

class ReviewUpdate(BaseModel):
    status: Optional[str] = None
    is_featured: Optional[bool] = None
    tags: Optional[List[str]] = None

class ReviewReplyCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    is_internal: bool = False

class ReviewReplyResponse(BaseModel):
    id: int
    review_id: int
    user_id: int
    content: str
    is_internal: bool
    created_at: datetime

    class Config:
        from_attributes = True

class ReviewResponse(BaseModel):
    id: int
    organization_id: int
    source: str
    author_name: Optional[str]
    author_email: Optional[str]
    rating: float
    title: Optional[str]
    content: str
    status: str
    sentiment: Optional[str]
    sentiment_score: Optional[float]
    sentiment_confidence: Optional[float]
    is_verified: bool
    is_featured: bool
    is_anonymous: bool
    helpful_count: int
    unhelpful_count: int
    replies: List[ReviewReplyResponse] = []
    tags: List[str] = []
    widget_key: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class ReviewList(BaseModel):
    items: List[ReviewResponse]
    total: int
    page: int
    per_page: int
    total_pages: int

class ReviewFilter(BaseModel):
    status: Optional[str] = None
    sentiment: Optional[str] = None
    source: Optional[str] = None
    min_rating: Optional[float] = None
    max_rating: Optional[float] = None
    is_featured: Optional[bool] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    search: Optional[str] = None
    sort_by: str = "created_at"
    sort_order: str = "desc"

class ReviewImport(BaseModel):
    source: str
    reviews: List[ReviewCreate]

class ReviewStats(BaseModel):
    total: int
    avg_rating: float
    five_star: int
    four_star: int
    three_star: int
    two_star: int
    one_star: int
    positive_pct: float
    neutral_pct: float
    negative_pct: float
    response_rate: float
