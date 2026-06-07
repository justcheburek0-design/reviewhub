"""Analytics Pydantic schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime

class DashboardStats(BaseModel):
    total_reviews: int = 0
    avg_rating: float = 0
    response_rate: float = 0
    sentiment_breakdown: Dict[str, int] = {}
    recent_reviews: List[dict] = []
    rating_distribution: Dict[str, int] = {}
    trends: List[dict] = []
    top_tags: List[dict] = []
    response_time_avg: float = 0
    widget_conversion_rate: float = 0

class AnalyticsResponse(BaseModel):
    date_from: str
    date_to: str
    total_reviews: int
    avg_rating: float
    rating_distribution: Dict[int, int] = {}
    sentiment_breakdown: Dict[str, int] = {}
    source_breakdown: Dict[str, int] = {}
    daily_trends: List[dict] = []
    hourly_distribution: List[int] = []
    top_keywords: List[dict] = []
    nps_score: Optional[float] = None
    ces_score: Optional[float] = None

class TimeSeriesData(BaseModel):
    date: str
    reviews: int
    avg_rating: float
    positive: int
    neutral: int
    negative: int

class NPSData(BaseModel):
    score: float
    promoters_count: int
    passives_count: int
    detractors_count: int
    promoters_pct: float
    passives_pct: float
    detractors_pct: float
    trend: List[dict] = []
