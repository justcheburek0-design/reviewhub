"""Review, Reply, Tag, and Source models."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, Enum as SAEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base
import enum

class ReviewStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    FLAGGED = "flagged"
    ARCHIVED = "archived"

class ReviewSource(str, enum.Enum):
    WIDGET = "widget"
    EMAIL = "email"
    API = "api"
    IMPORT = "import"
    MANUAL = "manual"
    GOOGLE = "google"
    FACEBOOK = "facebook"
    TRUSTPILOT = "trustpilot"
    YELP = "yelp"

class SentimentLabel(str, enum.Enum):
    VERY_POSITIVE = "very_positive"
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    VERY_NEGATIVE = "very_negative"

class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    source = Column(SAEnum(ReviewSource), default=ReviewSource.WIDGET)
    source_id = Column(String(255), nullable=True)  # External ID
    author_name = Column(String(255), nullable=True)
    author_email = Column(String(255), nullable=True)
    author_avatar = Column(String(500), nullable=True)
    rating = Column(Float, nullable=False)  # 1-5
    title = Column(String(500), nullable=True)
    content = Column(Text, nullable=False)
    status = Column(SAEnum(ReviewStatus), default=ReviewStatus.PENDING)
    sentiment = Column(SAEnum(SentimentLabel), nullable=True)
    sentiment_score = Column(Float, nullable=True)  # -1 to 1
    sentiment_confidence = Column(Float, nullable=True)  # 0 to 1
    sentiment_analyzed_at = Column(DateTime(timezone=True), nullable=True)
    is_verified = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)
    is_anonymous = Column(Boolean, default=False)
    helpful_count = Column(Integer, default=0)
    unhelpful_count = Column(Integer, default=0)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    metadata_json = Column(Text, nullable=True)  # JSON
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    organization = relationship("Organization", back_populates="reviews")
    user = relationship("User", back_populates="reviews")
    replies = relationship("ReviewReply", back_populates="review", lazy="selectin", cascade="all, delete-orphan")
    tags = relationship("ReviewTag", back_populates="review", lazy="selectin", cascade="all, delete-orphan")

class ReviewReply(Base):
    __tablename__ = "review_replies"

    id = Column(Integer, primary_key=True, index=True)
    review_id = Column(Integer, ForeignKey("reviews.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    is_internal = Column(Boolean, default=False)  # Internal note vs public reply
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    review = relationship("Review", back_populates="replies")

class ReviewTag(Base):
    __tablename__ = "review_tags"

    id = Column(Integer, primary_key=True, index=True)
    review_id = Column(Integer, ForeignKey("reviews.id"), nullable=False)
    tag = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    review = relationship("Review", back_populates="tags")

class ReviewSource(Base):
    __tablename__ = "review_sources"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    source_type = Column(String(50), nullable=False)
    name = Column(String(255), nullable=False)
    config = Column(Text, nullable=True)  # JSON
    is_active = Column(Boolean, default=True)
    last_sync = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
