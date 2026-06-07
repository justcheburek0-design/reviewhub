"""Integration and WebhookLog models."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum as SAEnum
from sqlalchemy.sql import func
from app.db.session import Base
import enum

class IntegrationType(str, enum.Enum):
    SLACK = "slack"
    DISCORD = "discord"
    WEBHOOK = "webhook"
    ZAPIER = "zapier"
    HUBSPOT = "hubspot"
    SALESFORCE = "salesforce"
    GOOGLE_SHEETS = "google_sheets"
    SHOPIFY = "shopify"
    WOOCOMMERCE = "woocommerce"
    ZENDESK = "zendesk"
    INTERCOM = "intercom"

class Integration(Base):
    __tablename__ = "integrations"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    integration_type = Column(SAEnum(IntegrationType), nullable=False)
    name = Column(String(255), nullable=False)
    config = Column(Text, nullable=False)  # JSON: webhook_url, channel, etc.
    is_active = Column(Boolean, default=True)
    last_triggered = Column(DateTime(timezone=True), nullable=True)
    trigger_count = Column(Integer, default=0)
    error_count = Column(Integer, default=0)
    last_error = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class WebhookLog(Base):
    __tablename__ = "webhook_logs"

    id = Column(Integer, primary_key=True, index=True)
    integration_id = Column(Integer, ForeignKey("integrations.id"), nullable=False)
    event_type = Column(String(100), nullable=False)
    payload = Column(Text, nullable=False)  # JSON
    response_status = Column(Integer, nullable=True)
    response_body = Column(Text, nullable=True)
    duration_ms = Column(Integer, nullable=True)
    success = Column(Boolean, default=False)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
