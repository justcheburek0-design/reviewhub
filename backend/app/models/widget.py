"""Widget and WidgetSettings models."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum as SAEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base
import enum

class WidgetType(str, enum.Enum):
    INLINE = "inline"
    POPUP = "popup"
    FLOATING = "floating"
    EMBED = "embed"
    CAROUSEL = "carousel"

class Widget(Base):
    __tablename__ = "widgets"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    widget_type = Column(SAEnum(WidgetType), default=WidgetType.INLINE)
    api_key = Column(String(255), unique=True, nullable=False)
    is_active = Column(Boolean, default=True)
    domains = Column(Text, nullable=True)  # JSON array of allowed domains
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    organization = relationship("Organization", back_populates="widgets")
    user = relationship("User", back_populates="widgets")
    settings = relationship("WidgetSettings", back_populates="widget", uselist=False, lazy="selectin")

class WidgetSettings(Base):
    __tablename__ = "widget_settings"

    id = Column(Integer, primary_key=True, index=True)
    widget_id = Column(Integer, ForeignKey("widgets.id"), nullable=False)
    theme = Column(String(50), default="light")
    primary_color = Column(String(7), default="#6366f1")
    text_color = Column(String(7), default="#1f2937")
    background_color = Column(String(7), default="#ffffff")
    border_radius = Column(Integer, default=8)
    font_family = Column(String(100), default="Inter")
    show_rating = Column(Boolean, default=True)
    show_date = Column(Boolean, default=True)
    show_author = Column(Boolean, default=True)
    show_avatar = Column(Boolean, default=True)
    show_helpful = Column(Boolean, default=True)
    show_reply = Column(Boolean, default=True)
    max_reviews = Column(Integer, default=10)
    sort_by = Column(String(50), default="newest")
    min_rating_filter = Column(Integer, default=1)
    require_approval = Column(Boolean, default=True)
    auto_moderation = Column(Boolean, default=False)
    email_notifications = Column(Boolean, default=True)
    custom_css = Column(Text, nullable=True)
    custom_js = Column(Text, nullable=True)
    header_text = Column(String(255), default="Customer Reviews")
    submit_button_text = Column(String(100), default="Submit Review")
    success_message = Column(String(500), default="Thank you for your review!")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    widget = relationship("Widget", back_populates="settings")
