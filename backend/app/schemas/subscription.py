"""Subscription Pydantic schemas."""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class PlanResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: Optional[str]
    price_monthly: float
    price_yearly: float
    max_reviews: int
    max_widgets: int
    max_members: int
    max_sources: int
    features: Optional[Dict[str, Any]]
    is_active: bool
    sort_order: int

    class Config:
        from_attributes = True

class SubscriptionResponse(BaseModel):
    id: int
    organization_id: int
    plan: PlanResponse
    status: str
    interval: str
    current_period_start: Optional[datetime]
    current_period_end: Optional[datetime]
    trial_ends_at: Optional[datetime]
    cancel_at_period_end: bool

    class Config:
        from_attributes = True

class CheckoutSessionRequest(BaseModel):
    plan_slug: str
    interval: str = "monthly"
    success_url: str
    cancel_url: str

class CheckoutSessionResponse(BaseModel):
    checkout_url: str
    session_id: str

class PortalSessionRequest(BaseModel):
    return_url: str

class PortalSessionResponse(BaseModel):
    portal_url: str

class InvoiceResponse(BaseModel):
    id: int
    amount: float
    currency: str
    status: str
    invoice_pdf: Optional[str]
    period_start: Optional[datetime]
    period_end: Optional[datetime]
    paid_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True
