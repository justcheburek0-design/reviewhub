"""Analytics and SentimentCache models."""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float
from sqlalchemy.sql import func
from app.db.session import Base

class AnalyticsSnapshot(Base):
    __tablename__ = "analytics_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    date = Column(String(10), nullable=False)  # YYYY-MM-DD
    total_reviews = Column(Integer, default=0)
    avg_rating = Column(Float, default=0)
    five_star_count = Column(Integer, default=0)
    four_star_count = Column(Integer, default=0)
    three_star_count = Column(Integer, default=0)
    two_star_count = Column(Integer, default=0)
    one_star_count = Column(Integer, default=0)
    positive_count = Column(Integer, default=0)
    neutral_count = Column(Integer, default=0)
    negative_count = Column(Integer, default=0)
    response_rate = Column(Float, default=0)
    avg_response_time_hours = Column(Float, default=0)
    widget_views = Column(Integer, default=0)
    widget_submissions = Column(Integer, default=0)
    conversion_rate = Column(Float, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class SentimentCache(Base):
    __tablename__ = "sentiment_cache"

    id = Column(Integer, primary_key=True, index=True)
    review_id = Column(Integer, ForeignKey("reviews.id"), nullable=False, unique=True)
    sentiment = Column(String(50), nullable=False)
    score = Column(Float, nullable=False)
    confidence = Column(Float, nullable=False)
    keywords = Column(Text, nullable=True)  # JSON array
    analyzed_at = Column(DateTime(timezone=True), server_default=func.now())
